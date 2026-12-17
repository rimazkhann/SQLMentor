# Academic assessment compliance matrix

| Requirement | Implemented evidence | Source | Validation / demonstration |
|---|---|---|---|
| 1. Existing ontology | Original OWL preserved; complete RDF inventory | SQLMentor.owl, ontology_service.py | Hash/count/content tests; ontology_inventory.json |
| 2. Knowledge representation | OWL classes/individuals/properties are primary educational source | services/ontology_service.py | Ontology Explorer; tests/test_ontology.py |
| 3. Python application | Flask auth, onboarding, lessons, SQL editor, assessments, profile, admin | application/routes.py, models.py, templates/ | tests/test_application.py; setup.bat/run.bat |
| 4. Runtime integration | Cached Owlready2 World, HermiT inference, dynamic concepts/exercises/hints | services/ontology_service.py | reasoning_validation.json; 21 SELECT dependents; HAVING chain |
| 5. Innovation | Objective-based adaptive paths, explainable evidence, mastery, uncertain misconception suggestions, progressive hints | services/tutoring.py, query_evaluator.py | Adaptive Simulator; tests/test_adaptive_learning.py; hint/mastery tests |
| 6. Evaluation | Diagnostic/final comparison, actual regression results, real-only CSV, feedback and limitations | assessment_service.py, routes.py, docs/ | test_report.md, exercise_validation.json, evaluation export |

## Detailed workflow coverage

| Area | Pages/API | Evidence or limit |
|---|---|---|
| Public | /, /about, /how-it-works, /login, /register | Working forms, validation, password hashing |
| Student onboarding | /onboarding, /profile | Experience, skill, objective; account email read-only |
| Learning | /dashboard, /curriculum, /learn/<id>, /playground | Real SQL, CodeMirror, schema preview, results, hints, dynamic mastery |
| Assessment | /assessments/diagnostic, /assessments/final, /assessment-results/<id> | Paired concept coverage; server-side scores; no hint/solution access |
| Evidence | /progress, /history, /recommendations | Persistent records; weak versus unassessed; relationship explanations |
| Graph | /knowledge-map, /api/ontology/graph | Actual direct/inferred graph, filters, path highlighting, textual alternative |
| Admin | /admin, /admin/students, /admin/students/<id> | Role-protected learner inspection |
| Analytics | /admin/exercises, /admin/misconceptions, /admin/evaluation | Actual counts, uncertain events, CSV |
| AI demonstration | /ontology, /reasoning, /simulator | Counts, source content, competency queries, hypothetical profiles |
| Security | /api/sql/execute, /api/exercises/submit | AST/authorizer/read-only/deadline/limits; separate practice DB |
| Usability | /profile feedback | Custom questionnaire; standard SUS UI remains unimplemented |

Paths in the Source column are relative to application/ unless otherwise stated. Tests establish implemented behaviour, not measured learning effectiveness. Read limitations.md for the practical scope of compliance.
