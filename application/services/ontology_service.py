"""OWL is the only domain knowledge source. Each app owns a cached Owlready World."""
from pathlib import Path
from owlready2 import World, sync_reasoner
from rdflib import Graph, RDF, OWL
class OntologyService:
    def __init__(self, path, hermit=True):
        path = Path(path)
        if not path.is_file(): raise RuntimeError(f'Ontology file missing: {path}')
        self.world = World()
        try:
            with path.open('rb') as source:
                self.onto = self.world.get_ontology(path.resolve().as_uri()).load(fileobj=source)
        except Exception as exc: raise RuntimeError(f'Cannot parse ontology: {exc}') from exc
        self.entities = {x.name: x for x in self.onto.individuals()}
        self.concepts = {x.name: x for x in self.onto.SQLConcept.instances()}
        self.direct = {k: {x.name for x in self.values(v, 'hasDirectPrerequisite')} for k,v in self.concepts.items()}
        self.asserted = {k: {x.name for x in self.values(v, 'hasPrerequisite')} for k,v in self.concepts.items()}
        self.method = 'Application graph traversal (ontology-derived fallback)'
        self.reasoner_error = ''
        if self.cycles(): raise RuntimeError('Ontology contains prerequisite cycles')
        if hermit:
            try:
                sync_reasoner([self.onto], infer_property_values=True, debug=0)
                self.method = 'HermiT OWL reasoning + application pedagogical graph traversal'
            except Exception as exc: self.reasoner_error = str(exc)[:1500]
        g = Graph().parse(path)
        self.statistics = {'classes': len(set(g.subjects(RDF.type, OWL.Class))), 'individuals': len(self.entities),
          'object_properties': len(set(g.subjects(RDF.type, OWL.ObjectProperty))),
          'data_properties': len(set(g.subjects(RDF.type, OWL.DatatypeProperty))), 'triples': len(g),
          'concepts': len(self.concepts), 'exercises': len(self.onto.Exercise.instances()),
          'hints': len(self.onto.Hint.instances()), 'misconceptions': len(self.onto.SQLMisconception.instances()),
          'resources': len(self.onto.LearningResource.instances()), 'iri': self.onto.base_iri}
    def values(self, obj, prop):
        v = getattr(obj, prop, [])
        return v if isinstance(v, list) else ([] if v is None else [v])
    def first(self, obj, prop, default=''):
        return next(iter(self.values(obj, prop)), default)
    def entity(self, key):
        v = self.entities.get(key)
        if v is None: raise KeyError(key)
        return v
    def closure(self, key):
        seen, pending = set(), list(self.direct[key] | self.asserted[key])
        while pending:
            p = pending.pop()
            if p not in seen:
                seen.add(p); pending.extend(self.direct.get(p,set()) | self.asserted.get(p,set()))
        seen.discard(key)
        return seen
    def cycles(self):
        visiting, done, found = set(), set(), []
        def visit(k):
            if k in visiting: found.append(k); return
            if k in done: return
            visiting.add(k)
            for p in self.direct.get(k,[]): visit(p)
            visiting.remove(k); done.add(k)
        for k in self.direct: visit(k)
        return found
    def path(self, target=None):
        result, seen = [], set()
        def visit(k):
            if k in seen: return
            seen.add(k)
            for p in sorted(self.direct[k]): visit(p)
            result.append(k)
        for k in ([target] if target else sorted(self.concepts)): visit(k)
        return result
    def exercises(self, key):
        c=self.concepts[key]
        return sorted(set(self.values(c,'hasExercise')) | {e for e in self.onto.Exercise.instances() if c in self.values(e,'assessesConcept')}, key=lambda e:e.name)
    def hints(self, exercise): return sorted(self.values(exercise,'hasHint'),key=lambda h:self.first(h,'hintOrder',0))
    def describe(self, key):
        c=self.concepts[key]
        return {'id':key,'iri':c.iri,'name':self.first(c,'conceptName',key),'description':self.first(c,'description'),
          'syntax':self.first(c,'syntaxExample'),'difficulty':self.first(self.first(c,'hasDifficulty',None),'label','Unspecified') if self.values(c,'hasDifficulty') else 'Unspecified',
          'minutes':self.first(c,'estimatedMinutes',0),'category': [x.name for x in c.is_a if hasattr(x,'name')],
          'direct':sorted(self.direct[key]),'prerequisites':sorted(self.closure(key)),
          'dependents': [k for k in self.concepts if key in self.closure(k)],
          'resources':[self.first(x,'resourceText') for x in self.values(c,'hasResource')],
          'exercises':[{'id':e.name,'iri':e.iri,'question':self.first(e,'questionText')} for e in self.exercises(key)]}
    def graph(self, inferred=False):
        return {'nodes':[{'data':{'id':k,'label':self.describe(k)['name'],'difficulty':self.describe(k)['difficulty'],'category':', '.join(self.describe(k)['category'])}} for k in self.path()],
          'edges':[{'data':{'id':k+'-'+p,'source':p,'target':k,'kind':'direct' if p in self.direct[k] else 'inferred'}} for k in self.concepts for p in (self.closure(k) if inferred else self.direct[k])]}
