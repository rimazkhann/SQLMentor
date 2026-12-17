import pytest
@pytest.mark.parametrize('profile,first',[
 ({},'FROM'),({'FROM':95},'SELECT'),({'FROM':95,'SELECT':95},'COUNT'),
 ({'FROM':95,'SELECT':95,'COUNT':95},'GROUP_BY'),
 ({'FROM':95,'SELECT':95,'COUNT':95,'GROUP_BY':95},'HAVING'),
 ({'FROM':95,'SELECT':30,'COUNT':95},'SELECT')])
def test_adaptive_profiles(app,profile,first):
    with app.app_context():
        recs=app.extensions['tutor'].recommendations(profile,'HAVING');assert recs[0]['id']==first
        assert recs[0]['eligible'];assert all('method' in r and 'threshold' in r for r in recs)
def test_advanced_mastered(app):
    with app.app_context():
        assert app.extensions['tutor'].recommendations({k:95 for k in app.extensions['ontology'].concepts},'CTE')==[]
def test_weak_vs_unknown(app):
    with app.app_context():
        rs=app.extensions['tutor'].recommendations({'FROM':30},'HAVING');h=next(r for r in rs if r['id']=='HAVING')
        assert h['missing']==['FROM'];assert set(h['unassessed'])=={'SELECT','COUNT','GROUP_BY'}
