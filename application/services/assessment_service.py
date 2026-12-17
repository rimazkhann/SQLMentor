"""Supplementary questions are explicitly linked to OWL IRIs; practical tasks remain OWL-owned."""
COVERAGE=['FROM','SELECT','WHERE','COUNT','GROUP_BY','INNER_JOIN','SUBQUERY','CTE']
SUPPLEMENTARY=[
 {'id':'mcq','type':'Multiple choice','concept':'DISTINCT','prompt':'Which clause removes duplicate rows?','options':['ORDER BY','DISTINCT','LIMIT'],'answer':'DISTINCT'},
 {'id':'syntax','type':'SQL syntax','concept':'WHERE','prompt':'Complete the keyword: SELECT * FROM students ___ age > 20','answer':'WHERE'},
 {'id':'interpret','type':'Query interpretation','concept':'COUNT','prompt':'SELECT COUNT(*) FROM students returns what?','options':['Number of student rows','All student names','Maximum age'],'answer':'Number of student rows'}]
def questions(o,kind):
    # Paired ontology exercise variants provide comparable, not psychometrically calibrated, coverage.
    idx=0 if kind=='diagnostic' else 1
    practical=[{'id':e.name,'type':'Practical SQL','concept':k,'prompt':o.first(e,'questionText')} for k in COVERAGE for e in [o.exercises(k)[idx]]]
    return [{k:v for k,v in q.items() if k!='answer'} for q in SUPPLEMENTARY]+practical
