"""AST validation plus SQLite authorizer, read-only URI and bounded execution."""
import sqlite3, time
from collections import Counter
from pathlib import Path
import sqlglot
from sqlglot import exp
class QueryError(Exception):
    def __init__(self,status,message): self.status=status; super().__init__(message)
class QueryEvaluator:
    def __init__(self, paths, timeout=1.0, max_rows=500): self.paths=paths; self.timeout=timeout; self.max_rows=max_rows
    def parse(self, sql):
        if not isinstance(sql,str) or not sql.strip() or len(sql)>10000: raise QueryError('restricted_operation','Enter a query of 1–10,000 characters.')
        try: trees=sqlglot.parse(sql,read='sqlite')
        except sqlglot.errors.ParseError as e: raise QueryError('syntax_error',str(e)) from e
        except (RecursionError, ValueError) as e: raise QueryError('restricted_operation','Query structure is too complex.') from e
        trees=[t for t in trees if t is not None and not isinstance(t,exp.Semicolon)]
        if len(trees)!=1 or not isinstance(trees[0],(exp.Select,exp.Union,exp.Intersect,exp.Except)):
            raise QueryError('restricted_operation','Only a single read-only SELECT or CTE is allowed.')
        tree=trees[0]
        forbidden=(exp.Insert,exp.Update,exp.Delete,exp.Create,exp.Drop,exp.Command,exp.Into)
        if any(isinstance(n,forbidden) for n in tree.walk()): raise QueryError('restricted_operation','This operation is restricted.')
        for t in tree.find_all(exp.Table):
            if t.db or t.catalog: raise QueryError('restricted_operation','Qualified database access is restricted.')
        return tree
    def execute(self, sql, path=None):
        self.parse(sql); started=time.perf_counter(); deadline=started+self.timeout
        def auth(action,a,b,database,trigger):
            if action==sqlite3.SQLITE_READ: return sqlite3.SQLITE_OK if a in ('students','courses') and (database=='main' or database is None and b=='') else sqlite3.SQLITE_DENY
            if action==sqlite3.SQLITE_FUNCTION:
                return sqlite3.SQLITE_OK if (b or '').lower() in {'count','sum','avg','min','max','abs','round','coalesce','ifnull','nullif','lower','upper','length','substr','substring','trim','ltrim','rtrim','like','glob','typeof','total'} else sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE) else sqlite3.SQLITE_DENY
        con=None
        try:
            con=sqlite3.connect(Path(path or self.paths[0]).resolve().as_uri()+'?mode=ro',uri=True)
            con.enable_load_extension(False); con.set_authorizer(auth)
            con.set_progress_handler(lambda: int(time.perf_counter()>deadline),1000)
            cur=con.execute(sql); rows=cur.fetchmany(self.max_rows+1)
            if len(rows)>self.max_rows: raise QueryError('result_limit','Result exceeds 500 rows. Add a filter or LIMIT.')
            return {'columns':[c[0] for c in cur.description], 'rows':[list(r) for r in rows], 'duration':round((time.perf_counter()-started)*1000,3)}
        except sqlite3.Error as e:
            msg=str(e)
            status='timeout' if 'interrupted' in msg else 'restricted_operation' if any(w in msg for w in ['authorized','prohibited']) else 'syntax_error'
            raise QueryError(status,msg) from e
        finally:
            if con: con.close()
    @staticmethod
    def same(a,b,ordered=False):
        def norm(rows):
            return [tuple(round(v,7) if isinstance(v,(int,float)) and not isinstance(v,bool) else v for v in row) for row in rows]
        aa,bb=norm(a['rows']),norm(b['rows'])
        return len(a['columns'])==len(b['columns']) and (aa==bb if ordered else Counter(aa)==Counter(bb))
    def demonstrates(self,tree,key):
        types={'SELECT':exp.Select,'FROM':exp.From,'DISTINCT':exp.Distinct,'WHERE':exp.Where,'AND':exp.And,'OR':exp.Or,'LIKE':exp.Like,'IN':exp.In,'BETWEEN':exp.Between,'ORDER_BY':exp.Order,'LIMIT':exp.Limit,'COUNT':exp.Count,'SUM':exp.Sum,'AVG':exp.Avg,'MIN':exp.Min,'MAX':exp.Max,'GROUP_BY':exp.Group,'HAVING':exp.Having,'SUBQUERY':exp.Subquery,'UNION':exp.Union,'CTE':exp.CTE}
        if key in ('INNER_JOIN','LEFT_JOIN'):
            return any(j.args.get('on') is not None and (j.side=='LEFT' if key=='LEFT_JOIN' else j.side=='' and j.kind in ('','INNER')) for j in tree.find_all(exp.Join))
        return tree.find(types[key]) is not None if key in types else True
    def evaluate(self,sql,expected,key,ordered=False):
        try:
            tree=self.parse(sql); actual=self.execute(sql)
            if not self.demonstrates(tree,key): return dict(actual,status='missing_concept',correct=False,feedback='Demonstrate '+key.replace('_',' ')+' in your query.')
            for path in self.paths:
                try: target=self.execute(expected,path)
                except QueryError as e: return {'status':'internal_error','correct':False,'feedback':'The reference query could not be evaluated. No mastery penalty.'}
                candidate=actual if path==self.paths[0] else self.execute(sql,path)
                if not self.same(candidate,target,ordered): return dict(actual,status='incorrect_result',correct=False,feedback='The result differs from the exercise requirements. Check columns, filters, joins and duplicates.')
            return dict(actual,status='correct',correct=True,feedback='Correct. Your query meets the requirements on both practice datasets.')
        except QueryError as e: return {'status':e.status,'correct':False,'feedback':str(e),'rows':[],'columns':[],'duration':0}
