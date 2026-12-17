import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from application.services.ontology_service import OntologyService
from rdflib import Graph
p=Path(__file__).resolve().parents[1]/'SQLMentor.owl';o=OntologyService(p,False)
g=Graph().parse(p)
report={'statistics':o.statistics,'namespaces':{str(k):str(v) for k,v in g.namespaces()},'classes':[x.iri for x in o.onto.classes()], 'object_properties':[x.iri for x in o.onto.object_properties()],'data_properties':[x.iri for x in o.onto.data_properties()], 'individuals':{e.iri:{p.name:[str(v.iri) if hasattr(v,'iri') else str(v) for v in p[e]] for p in e.get_properties()} for e in o.onto.individuals()}, 'concepts':[o.describe(k) for k in o.path()],'expected_queries':{e.iri:o.first(e,'expectedQuery') for e in o.onto.Exercise.instances()}, 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
reports = Path(__file__).resolve().parents[1] / 'instance' / 'reports'
reports.mkdir(parents=True, exist_ok=True)
(reports / 'ontology_inventory.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(o.statistics,indent=2));print('Full inventory: instance/reports/ontology_inventory.json')
