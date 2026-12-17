import pytest
from application.services.query_evaluator import QueryError,QueryEvaluator
@pytest.mark.parametrize('key',['FROM','SELECT','DISTINCT','WHERE','AND','OR','LIKE','IN','BETWEEN','ORDER_BY','LIMIT','COUNT','SUM','AVG','MIN','MAX','GROUP_BY','HAVING','INNER_JOIN','LEFT_JOIN','SUBQUERY','UNION','CTE'])
@pytest.mark.parametrize('variant',[0,1])
def test_all_reference_queries(o,evaluator,key,variant):
    e=o.exercises(key)[variant];q=o.first(e,'expectedQuery')
    r=evaluator.evaluate(q,q,key,bool(o.first(e,'requiresOrdering',False)))
    assert r['correct'],(e.name,r)
@pytest.mark.parametrize('q',["select * from students where 20 < age","SELECT s.* FROM students AS s WHERE s.age>20",'SELECT * FROM students WHERE age > 20;'])
def test_equivalent(evaluator,q): assert evaluator.evaluate(q,'SELECT * FROM students WHERE age>20','WHERE')['correct']
@pytest.mark.parametrize('q',['DROP TABLE students','DELETE FROM students','UPDATE students SET age=0','INSERT INTO students VALUES(1,2,3,4)','ALTER TABLE students ADD COLUMN x','CREATE TABLE x(id)','ATTACH DATABASE \'x\' AS other','DETACH DATABASE main','PRAGMA database_list','SELECT 1; SELECT 2','SELECT load_extension(\'evil\')','SELECT readfile(\'app.py\')','SELECT * FROM sqlite_master','SELECT * FROM main.students','SELECT * FROM user','WITH x AS (DELETE FROM students RETURNING *) SELECT * FROM x'])
def test_security(evaluator,q):
    with pytest.raises(QueryError):evaluator.execute(q)
def test_syntax_error(evaluator):
    with pytest.raises(QueryError):evaluator.execute('SELECT FROM WHERE')
@pytest.mark.parametrize('q',['SELECT missing FROM students','SELECT * FROM absent'])
def test_missing_schema(evaluator,q):
    with pytest.raises(QueryError,match='no such'):evaluator.execute(q)
def test_incorrect_results(evaluator):assert not evaluator.evaluate('SELECT * FROM students WHERE age<20','SELECT * FROM students WHERE age>20','WHERE')['correct']
def test_ordering(evaluator):
    expected='SELECT id FROM students ORDER BY id ASC'
    assert not evaluator.evaluate('SELECT id FROM students ORDER BY id DESC',expected,'ORDER_BY',True)['correct']
    assert evaluator.evaluate('SELECT id FROM students ORDER BY id DESC',expected,'ORDER_BY',False)['correct']
def test_missing_concept(evaluator):assert evaluator.evaluate('SELECT age FROM students','SELECT DISTINCT age FROM students','DISTINCT')['status']=='missing_concept'
def test_duplicates_and_null(evaluator):
    assert not evaluator.same({'columns':['x'],'rows':[[None],[None]]},{'columns':['x'],'rows':[[None]]})
    assert evaluator.same({'columns':['a'],'rows':[[None],[1.000000001]]},{'columns':['alias'],'rows':[[1],[None]]})
def test_empty_column_order(evaluator):
    assert evaluator.same({'columns':['a'],'rows':[]},{'columns':['b'],'rows':[]})
    assert not evaluator.same({'columns':['a','b'],'rows':[[1,2]]},{'columns':['b','a'],'rows':[[2,1]]})
def test_timeout(evaluator):
    bounded=QueryEvaluator(evaluator.paths,timeout=.005)
    with pytest.raises(QueryError) as exc: bounded.execute('WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM n) SELECT SUM(x) FROM n')
    assert exc.value.status=='timeout'
def test_row_limit(evaluator):
    with pytest.raises(QueryError) as exc:evaluator.execute('SELECT a.id FROM students a, students b, students c')
    assert exc.value.status=='result_limit'
def test_length_limit(evaluator):
    with pytest.raises(QueryError):evaluator.execute('SELECT '+('1,'*10000)+'1')
def test_readonly_file(evaluator):
    before=evaluator.execute('SELECT COUNT(*) FROM students')
    with pytest.raises(QueryError):evaluator.execute('DELETE FROM students')
    assert evaluator.execute('SELECT COUNT(*) FROM students')['rows']==before['rows']
def test_internal_reference_error(evaluator):assert evaluator.evaluate('SELECT name FROM students','SELECT missing FROM students','SELECT')['status']=='internal_error'
def test_join_usage(evaluator):
    assert not evaluator.demonstrates(evaluator.parse('SELECT * FROM students CROSS JOIN courses'),'INNER_JOIN')
    assert not evaluator.demonstrates(evaluator.parse('SELECT * FROM students JOIN courses ON students.course_id=courses.id'),'LEFT_JOIN')

def test_trailing_comment(evaluator):
    assert evaluator.evaluate('SELECT * FROM students; -- my query','SELECT * FROM students','FROM')['correct']
