# Ontology integration

Original root SQLMentor.owl is preserved byte for byte; original_ontology.sha256 stores its hash, checked by tests. There are no ontology edits or replacement domain tables. ontology_inventory.json includes namespaces, every individual, class membership and property values; regenerate with scripts/inspect_ontology.py.

Actual counts: 14 classes, 257 individuals, 11 object properties, 13 datatype properties, 1,838 triples, 23 concepts, 46 exercises, 138 hints, 23 misconceptions and 23 resources. Three LearningLevel individuals supply difficulty. The ontology's fictional Learner is not imported as a real account.

Classes: SQLConcept; BasicConcept, FilteringConcept, SortingConcept, AggregationConcept, GroupingConcept, JoinConcept, AdvancedConcept; LearningLevel; LearningResource; Exercise; Hint; SQLMisconception; Learner.

Object properties: hasDirectPrerequisite, hasPrerequisite, isPrerequisiteOf, hasDifficulty, hasExercise, assessesConcept, hasResource, hasMisconception, hasHint, indicatesKnowledgeGap, masteredConcept.

Datatype properties: conceptName, description, syntaxExample, difficultyScore, estimatedMinutes, resourceText, questionText, expectedQuery, requiresOrdering, hintText, hintOrder, errorPattern, feedbackText.

Namespace: https://example.org/ontologies/sql-tutor# . Safe local names identify URLs; complete IRIs identify SQLite associations. Properties are lists; singular display fields explicitly select a first value. Owlready2 resolves nested RDF/XML declarations and inverse links. Direct asserted and derived edges remain distinct.

Owlready2 loads a binary file object for Windows-compatible paths. Each app owns a World, loaded/classified once at startup. RDFLib provides inspection and counts. HermiT uses sync_reasoner(infer_property_values=True), following [Owlready2 documentation](https://owlready2.readthedocs.io/en/v0.42/reasoning.html). Java failures select a labelled graph fallback. Parsing failures never substitute fake knowledge.

Every original third hint contains a complete reference answer. Normal hint access gates that text and repeats preceding ontology guidance with a disclosure notice. Reveal solution retrieves the original expectedQuery, logs assistance and is forbidden during formal assessments. Administrator inspection can view source hints.

All expected queries were inspected before schema design. They require students(id,name,age,course_id) and courses(id,name), matching the ontology schema comment. All 46 pass on both datasets; exercise_validation.json contains actual results. No supplied query/schema incompatibilities remain.

```mermaid
flowchart LR
  OWL[Original SQLMentor.owl] --> Load[Owlready2 World]
  Load --> Validate[HermiT validation and inference]
  Validate --> Cache[Cached entities and asserted links]
  Validate -->|Java failure| Fallback[Labelled graph fallback]
  Cache --> Traverse[Prerequisite traversal]
  Fallback --> Traverse
  Traverse --> Tutor[Adaptive tutor and knowledge map]
  OWL --> RDF[RDFLib inspection]
```
