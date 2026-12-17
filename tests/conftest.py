import pytest
from application import create_app
from application.extensions import db
from application.models import User
from werkzeug.security import generate_password_hash
@pytest.fixture(scope='session')
def app(tmp_path_factory):
    root=tmp_path_factory.mktemp('sqlmentor')
    app=create_app({'TESTING':True,'SECRET_KEY':'testing-only','HERMIT':False,'WTF_CSRF_ENABLED':False,'SQLALCHEMY_DATABASE_URI':'sqlite:///'+str(root/'app.db'),'PRACTICE_PATH':root/'practice.db'})
    return app
@pytest.fixture
def client(app):
    with app.app_context():
        db.drop_all();db.create_all()
        db.session.add_all([User(name='Test Student',email='student@example.test',password=generate_password_hash('testing-password'),onboarded=True,objective='CTE'),User(name='Administrator',email='admin@example.test',password=generate_password_hash('testing-password'),role='admin',onboarded=True)])
        db.session.commit()
    return app.test_client()
@pytest.fixture
def student(client):
    client.post('/login',data={'email':'student@example.test','password':'testing-password'})
    return client
@pytest.fixture
def admin(client):
    client.post('/login',data={'email':'admin@example.test','password':'testing-password'})
    return client
@pytest.fixture(scope='session')
def o(app): return app.extensions['ontology']
@pytest.fixture(scope='session')
def evaluator(app): return app.extensions['evaluator']
