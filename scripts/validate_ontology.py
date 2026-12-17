import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from application.services.ontology_service import OntologyService
o=OntologyService(Path(__file__).resolve().parents[1]/'SQLMentor.owl')
report={'method':o.method,'error':o.reasoner_error,'statistics':o.statistics,'cycles':o.cycles(),'select_dependents':sorted(k for k in o.concepts if 'SELECT' in o.closure(k)),'having_prerequisites':sorted(o.closure('HAVING')),'hermit_select_dependents': sorted(c.name for c in o.onto.SQLConcept.instances() if o.concepts['SELECT'] in o.values(c,'hasPrerequisite'))}
assert len(report['select_dependents'])==21
if not o.reasoner_error:assert len(report['hermit_select_dependents'])==21
reports = Path(__file__).resolve().parents[1] / 'instance' / 'reports'
reports.mkdir(parents=True, exist_ok=True)
(reports / 'reasoning_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report,indent=2))
