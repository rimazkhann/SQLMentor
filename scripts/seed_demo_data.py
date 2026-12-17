"""Generate optional development accounts. --refresh-data rebuilds only flagged demo learning evidence."""
import sys,secrets,json,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from application import create_app
from application.extensions import db
from application.models import User,Activity,Attempt,Mastery,Assessment,HintUsage,MisconceptionEvent,RecommendationLog,Feedback
from werkzeug.security import generate_password_hash
parser=argparse.ArgumentParser();parser.add_argument('--refresh-data',action='store_true');args=parser.parse_args()
app=create_app()
with app.app_context():
    o=app.extensions['ontology'];tutor=app.extensions['tutor']
    dest=Path(app.instance_path)/'demo_accounts.json';credentials=json.loads(dest.read_text()) if dest.exists() else []
    for role,level in [('admin','Administrator'),('student','Beginner'),('student','Intermediate'),('student','Advanced')]:
        email=level.lower()+'@demo.sqlmentor.test';u=User.query.filter_by(email=email).first();new=u is None
        if u and not u.demo:raise RuntimeError('Refusing to modify a real account')
        if new:
            password=secrets.token_urlsafe(15)
            u=User(email=email,name=level+' Demo',password=generate_password_hash(password),role=role,demo=True,onboarded=True,objective='CTE',skill=level)
            db.session.add(u);db.session.commit()
            credentials.append({'email':email,'password':password,'role':role,'source':'SIMULATED DEMONSTRATION ONLY'})
            # Persist immediately so an interrupted seed never loses account credentials.
            dest.write_text(json.dumps(credentials,indent=2))
        if not new and not args.refresh_data:continue
        if args.refresh_data:
            for model in [MisconceptionEvent,HintUsage,Mastery,RecommendationLog,Feedback,Activity,Attempt,Assessment]:model.query.filter_by(user_id=u.id).delete(synchronize_session=False)
            db.session.commit()
        count={'Beginner':2,'Intermediate':12,'Advanced':23}.get(level,0)
        ordered=sorted(o.path(),key=lambda k:(o.first(o.concepts[k],'difficultyScore',1),o.path().index(k)))
        for key in ordered[:count]:
            for e in o.exercises(key):tutor.submit(u,e,o.first(e,'expectedQuery'))
        if role=='student':
            db.session.add(Activity(user_id=u.id,kind='demo',detail='SIMULATED: ontology exercises completed for demonstration',seconds=count*480));db.session.commit()
    print(f'Demo accounts ready. Credentials: {dest}')
    print('Keep this ignored local file private. Existing passwords are never reset.')
