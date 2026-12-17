import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + str(ROOT / 'instance/sqlmentor.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('HTTPS_ONLY') == '1'
    MAX_CONTENT_LENGTH = 65536
    ONTOLOGY_PATH = ROOT / 'SQLMentor.owl'
    PRACTICE_PATH = ROOT / 'instance/practice.db'
    HERMIT = os.environ.get('HERMIT', '1') == '1'
    MASTERY_THRESHOLD = 80
    MASTERY_WEIGHTS = {'practice': .6, 'assessment': .3, 'independence': .1}
