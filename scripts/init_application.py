import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from application import create_app
app=create_app();print('Application and practice databases initialised.')
print('Reasoning:',app.extensions['ontology'].method if app.extensions['ontology'] else app.config.get('STARTUP_ERROR'))
raise SystemExit(0 if app.extensions['ontology'] else 1)
