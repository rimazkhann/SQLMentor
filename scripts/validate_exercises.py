import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from application import create_app
app=create_app();o=app.extensions['ontology'];ev=app.extensions['evaluator'];rows=[]
for e in o.onto.Exercise.instances():
    q=o.first(e,'expectedQuery'); key=o.first(e,'assessesConcept').name
    r=ev.evaluate(q,q,key,bool(o.first(e,'requiresOrdering',False)))
    rows.append({'exercise':e.name,'correct':r['correct'],'status':r['status'],'duration_ms':r.get('duration',0)})
reports = Path(__file__).resolve().parents[1] / 'instance' / 'reports'
reports.mkdir(parents=True, exist_ok=True)
(reports / 'exercise_validation.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
print(f'{sum(r["correct"] for r in rows)}/{len(rows)} reference answers passed on two datasets')
raise SystemExit(0 if all(r['correct'] for r in rows) else 1)
