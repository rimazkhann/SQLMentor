import pytest
from application.models import User,Mastery,Attempt,Assessment,HintUsage,MisconceptionEvent
from application.extensions import db
@pytest.mark.parametrize('path',['/','/about','/how-it-works','/login','/register'])
def test_public(client,path):assert client.get(path).status_code==200
@pytest.mark.parametrize('path',['/dashboard','/curriculum','/learn/FROM','/playground','/recommendations','/progress','/history','/knowledge-map','/profile','/assessments/diagnostic','/assessments/final'])
def test_student_pages(student,path):assert student.get(path).status_code==200
@pytest.mark.parametrize('path',['/admin','/admin/students','/admin/exercises','/admin/misconceptions','/admin/evaluation','/ontology','/reasoning','/simulator','/admin/students/1'])
def test_admin_pages(admin,path):assert admin.get(path).status_code==200
@pytest.mark.parametrize('path',['/admin','/ontology','/reasoning','/simulator','/admin/export.csv','/admin/students/2'])
def test_access_control(student,path):assert student.get(path).status_code==403
@pytest.mark.parametrize('path',['/api/concepts','/api/progress','/api/recommendations','/api/ontology/graph'])
def test_api_requires_auth(client,path):assert client.get(path).status_code==401
def test_registration(client,app):
    r=client.post('/register',data={'name':'New Student','email':'new@example.test','password':'a-long-password'});assert r.status_code==302
    with app.app_context():
        u=User.query.filter_by(email='new@example.test').one();assert u.role=='student';assert u.password!='a-long-password'
    assert client.get('/onboarding').status_code==200
    assert client.post('/onboarding',data={'name':'New Student','experience':'None','skill':'Beginner','objective':'HAVING'}).status_code==302
def test_invalid_registration(client):
    assert client.post('/register',data={'name':'x','email':'broken','password':'x'}).status_code==200
def test_bad_login(client):assert b'incorrect' in client.post('/login',data={'email':'student@example.test','password':'wrong'}).data
def test_student_submit_and_persistence(student,app):
    r=student.post('/api/exercises/submit',json={'exercise':'Exercise_FROM_1','query':'SELECT * FROM students','student_id':2,'mastery':100});assert r.json['data']['correct']
    with app.app_context():
        assert Attempt.query.filter_by(user_id=1).count()==1;assert Attempt.query.filter_by(user_id=2).count()==0
        m=Mastery.query.filter_by(user_id=1).one();assert m.score==100
    assert student.get('/api/progress').json['data']['completed']==1
    student.post('/logout');student.post('/login',data={'email':'student@example.test','password':'testing-password'})
    assert student.get('/api/progress').json['data']['scores']['FROM']==100
def test_unknown_evidence(student):
    data=student.get('/api/progress').json['data'];assert all(v is None for v in data['scores'].values())
    recs=student.get('/api/recommendations').json['data'];assert recs[0]['id']=='FROM';assert recs[0]['eligible']
    assert any(r['unassessed'] for r in recs)
def test_hint_progression(student,app):
    for level in [1,2,3,3]:
        r=student.post('/api/exercises/hint',json={'exercise':'Exercise_WHERE_1'});assert r.json['data']['level']==level
    assert student.post('/api/exercises/hint',json={'exercise':'Exercise_WHERE_1','solution':True}).json['data']['level']==4
    with app.app_context():assert HintUsage.query.count()==5
def test_hints_affect_independence(student):
    student.post('/api/exercises/hint',json={'exercise':'Exercise_FROM_1'})
    student.post('/api/exercises/submit',json={'exercise':'Exercise_FROM_1','query':'SELECT * FROM students'})
    assert 80<student.get('/api/progress').json['data']['scores']['FROM']<100
def test_mastery_recovers(student):
    for query in ['SELECT name FROM students','SELECT * FROM students']:
        student.post('/api/exercises/submit',json={'exercise':'Exercise_FROM_1','query':query})
    assert student.get('/api/progress').json['data']['scores']['FROM']==100
def test_misconception(student,app):
    r=student.post('/api/exercises/submit',json={'exercise':'Exercise_WHERE_1','query':'SELECT * FROM students'})
    assert r.json['data']['misconceptions'];assert 'Possible' in r.json['data']['misconceptions'][0]['evidence']
    with app.app_context():assert MisconceptionEvent.query.count()==1
def test_answers_not_exposed(student):
    r=student.get('/api/concepts/WHERE');assert 'expectedQuery' not in r.get_data(as_text=True)
    assert student.get('/api/ontology/inspect/WHERE').status_code==403
def test_assessment(student,app,o):
    from application.services.assessment_service import questions,SUPPLEMENTARY
    student.post('/assessments/diagnostic')
    assert student.post('/api/exercises/hint',json={'exercise':'Exercise_FROM_1','solution':True}).status_code==403
    assert student.post('/api/sql/execute',json={'query':'SELECT * FROM students'}).status_code==403
    answers={q['id']:q['answer'] for q in SUPPLEMENTARY}
    for q in questions(o,'diagnostic'):
        if q['type']=='Practical SQL':answers[q['id']]=o.first(o.entity(q['id']),'expectedQuery')
    r=student.post('/api/assessments/submit',json={'answers':answers,'score':0,'user_id':2});assert r.status_code==200,r.json
    with app.app_context():
        a=Assessment.query.one();assert a.score==100;assert a.user_id==1;assert a.completed
    assert student.get(r.json['url']).status_code==200
    assert student.get('/api/progress').json['data']['scores']['LEFT_JOIN'] is None
def test_simulator_no_mutation(admin,app):
    with app.app_context():before=(Mastery.query.count(),Attempt.query.count())
    r=admin.post('/api/reasoning/simulate',json={'scores':{'FROM':90,'SELECT':90,'COUNT':50},'target':'HAVING'})
    assert r.status_code==200;assert r.json['data'][0]['id']=='COUNT'
    with app.app_context():assert before==(Mastery.query.count(),Attempt.query.count())
@pytest.mark.parametrize('scores',[{'SELECT':101},{'SELECT':-1},{'SELECT':'100'},{'SELECT':True},{'absent':1}])
def test_simulator_validation(admin,scores):assert admin.post('/api/reasoning/simulate',json={'scores':scores}).status_code==400
def test_export_admin(admin):
    r=admin.get('/admin/export.csv');assert r.status_code==200;assert b'participant_id' in r.data;assert b'student@example.test' not in r.data
def test_feedback(student):assert student.post('/feedback',data={'rating':4,'comment':'Clear lessons'}).status_code==302
def test_csrf(app,client):
    app.config['WTF_CSRF_ENABLED']=True
    try:assert client.post('/login',data={'email':'student@example.test','password':'testing-password'}).status_code==400
    finally:app.config['WTF_CSRF_ENABLED']=False
def test_no_mastery_penalty_internal(student,app,monkeypatch):
    def fail(*a,**k):return {'correct':False,'status':'internal_error','feedback':'Reference unavailable','duration':0}
    monkeypatch.setattr(app.extensions['evaluator'],'evaluate',fail)
    student.post('/api/exercises/submit',json={'exercise':'Exercise_FROM_1','query':'SELECT * FROM students'})
    assert student.get('/api/progress').json['data']['scores']['FROM'] is None
@pytest.mark.parametrize('data',[{}, {'query':None},{'query':['SELECT 1']}])
def test_payload_validation(student,data):assert student.post('/api/sql/execute',json=data).status_code==422
def test_cross_student_results(student,app):
    with app.app_context():
        a=Assessment(user_id=2,kind='final',completed=True,score=100);db.session.add(a);db.session.commit();aid=a.id
    assert student.get('/assessment-results/'+str(aid)).status_code==403
def test_malformed_exercise_identifier(student):
    assert student.post('/api/exercises/submit',json={'exercise':{},'query':'SELECT 1'}).status_code==400

def test_assessment_internal_failure_rolls_back(student,app,o,monkeypatch):
    from application.services.assessment_service import questions,SUPPLEMENTARY
    student.post('/assessments/diagnostic')
    answers={q['id']:q['answer'] for q in SUPPLEMENTARY}
    for q in questions(o,'diagnostic'):
        if q['type']=='Practical SQL':answers[q['id']]=o.first(o.entity(q['id']),'expectedQuery')
    original=app.extensions['evaluator'].evaluate
    def fail(sql,expected,key,*args,**kwargs):
        if key=='SELECT':return {'correct':False,'status':'internal_error','feedback':'Unavailable','duration':0}
        return original(sql,expected,key,*args,**kwargs)
    monkeypatch.setattr(app.extensions['evaluator'],'evaluate',fail)
    assert student.post('/api/assessments/submit',json={'answers':answers}).status_code==503
    with app.app_context():
        assert Attempt.query.count()==0
        assert Mastery.query.count()==0
        assert not Assessment.query.one().completed

def test_third_hint_does_not_reveal_solution(student,o):
    for _ in range(3):r=student.post('/api/exercises/hint',json={'exercise':'Exercise_WHERE_1'})
    assert o.first(o.entity('Exercise_WHERE_1'),'expectedQuery') not in r.json['data']['text']
