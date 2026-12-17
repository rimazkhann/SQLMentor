import hashlib
from pathlib import Path
import pytest

def test_original_unchanged():
    assert hashlib.sha256(Path('SQLMentor.owl').read_bytes()).hexdigest()==Path('docs/original_ontology.sha256').read_text().strip()
def test_counts(o):
    assert o.statistics==dict(classes=14,individuals=257,object_properties=11,data_properties=13,triples=1838,concepts=23,exercises=46,hints=138,misconceptions=23,resources=23,iri='https://example.org/ontologies/sql-tutor#')
@pytest.mark.parametrize('name','SQLConcept BasicConcept FilteringConcept SortingConcept AggregationConcept GroupingConcept JoinConcept AdvancedConcept LearningLevel LearningResource Exercise Hint SQLMisconception Learner'.split())
def test_classes(o,name): assert getattr(o.onto,name) is not None
@pytest.mark.parametrize('name','hasDirectPrerequisite hasPrerequisite isPrerequisiteOf hasDifficulty hasExercise assessesConcept hasResource hasMisconception hasHint indicatesKnowledgeGap masteredConcept conceptName description syntaxExample difficultyScore estimatedMinutes resourceText questionText expectedQuery requiresOrdering hintText hintOrder errorPattern feedbackText'.split())
def test_properties(o,name): assert getattr(o.onto,name) is not None
def test_all_content(o):
    for key in o.concepts:
        c=o.describe(key);assert c['iri'].startswith('https:');assert c['description'];assert c['syntax'];assert c['difficulty'] in ('Beginner','Intermediate','Advanced');assert c['resources'];assert len(c['exercises'])==2
        assert o.values(o.concepts[key],'hasMisconception')
        for e in o.exercises(key):
            assert o.concepts[key] in o.values(e,'assessesConcept')
            assert o.first(e,'expectedQuery')
            hints=o.hints(e);assert len(hints)==3
            assert [o.first(h,'hintOrder') for h in hints]==[1,2,3]
def test_select_regression(o): assert len([k for k in o.concepts if 'SELECT' in o.closure(k)])==21
def test_having_chain(o):
    assert o.direct['HAVING']=={'GROUP_BY'}
    assert o.closure('HAVING')=={'GROUP_BY','COUNT','SELECT','FROM'}
def test_topological(o):
    path=o.path()
    for k in path:
        assert all(path.index(p)<path.index(k) for p in o.direct[k])
def test_cycle_detection(o):
    o.direct['FROM'].add('HAVING')
    try: assert o.cycles()
    finally:o.direct['FROM'].remove('HAVING')
def test_foundations(o): assert [k for k,v in o.direct.items() if not v]==['FROM']
def test_graph_distinction(o):
    g=o.graph(True);assert any(e['data']['kind']=='inferred' for e in g['edges'])
    assert len(o.graph()['nodes'])==23
    assert all(e['data']['kind']=='direct' for e in o.graph()['edges'])
def test_missing_file(tmp_path):
    from application.services.ontology_service import OntologyService
    with pytest.raises(RuntimeError,match='missing'):OntologyService(tmp_path/'absent.owl')
def test_parse_error(tmp_path):
    from application.services.ontology_service import OntologyService
    p=tmp_path/'broken.owl';p.write_text('invalid')
    with pytest.raises(RuntimeError,match='parse'):OntologyService(p)
def test_hermit_failure_label(monkeypatch):
    import application.services.ontology_service as module
    def fail(*a,**k):raise RuntimeError('Java unavailable')
    monkeypatch.setattr(module,'sync_reasoner',fail)
    o=module.OntologyService('SQLMentor.owl')
    assert 'fallback' in o.method and 'Java unavailable' in o.reasoner_error
