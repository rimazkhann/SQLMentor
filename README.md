# SQLMentor

**Learn SQL intelligently.** A working Flask application using the supplied OWL ontology as its educational knowledge base. No external AI API or paid service is needed.

## Quick start on Windows

Python 3.11+ and Java on PATH are recommended. Tested here with Python 3.13.3 and Java 23.0.1. No system software is installed by the scripts.

```bat
setup.bat
run.bat
```

Open http://localhost:5000. Register, complete onboarding and start a diagnostic. The Flask server binds to loopback only. WAMP/PHP is not required.

Optional development demonstration accounts:

```bat
.venv\Scripts\python.exe scripts\seed_demo_data.py
```

Unique generated passwords are saved in **instance/demo_accounts.json**, which is Git-ignored. Four accounts are created: administrator, beginner, intermediate and advanced. Existing passwords are preserved. `--refresh-data` rebuilds only records explicitly flagged as simulated. Demo records are excluded from the normal evaluation export.

## Manual installation

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python scripts\init_application.py
python scripts\validate_ontology.py
python scripts\validate_exercises.py
python app.py
```

If ensurepip fails, use `python -m pip --python .venv\Scripts\python.exe install pip`, then continue. Dependencies and local frontend assets are pinned; requirements-lock.txt records the complete tested Python environment. Installation needs internet unless packages are cached; the installed app works offline.

`run.bat` loads optional `.env` key/value settings. Copy `.env.example` if needed. Python commands use environment variables directly. A persistent random session key is created in instance/.session-key when SECRET_KEY is absent. Keep it private. HTTPS_ONLY=1 is for HTTPS deployments. HERMIT=0 explicitly selects graph fallback.

## Java and HermiT

Check `java -version`. Set JAVA_HOME to your JDK and add its bin directory to PATH. Owlready2 bundles HermiT. At startup it validates the ontology and materialises property inferences once. Pedagogical graph traversal provides paths and explanations. Java errors are recorded and labelled in Ontology Explorer. An invalid/missing ontology produces a service-unavailable page. The original SQLMentor.owl is never rewritten.

## Verification and documentation

```bat
python -m pytest -q --junitxml=docs/test_results.xml
python scripts\validate_ontology.py
python scripts\validate_exercises.py
```

See [test report](docs/test_report.md), [implementation report](docs/implementation_report.md), [compliance matrix](docs/compliance_matrix.md), [user guide](docs/user_guide.md), [architecture](docs/system_architecture.md) and [limitations](docs/limitations.md). Tests use isolated temporary databases.

## Project structure

```text
SQLMentor.owl                 Preserved original ontology
app.py, config.py            Entry point and central settings
application/
  __init__.py                Flask factory and startup integration
  extensions.py, models.py   Authentication and learner persistence
  routes.py                  Role-protected page routes and JSON APIs
  services/
    ontology_service.py      Cached Owlready2 and RDFLib integration
    query_evaluator.py       SQL parsing, execution and evaluation
    tutoring.py              Mastery, adaptation and misconceptions
    assessment_service.py    Paired coverage and supplementary questions
  templates/                 Public, student and administrator interfaces
  static/                    Responsive design, JS and licensed vendor assets
database/                    Reproducible practice schema and seed
scripts/                     Inspection, validation, initialisation, demo seed
tests/                       Ontology, SQL, adaptation and application tests
docs/                        Reports, inventory, diagrams and methodology
instance/                    Private generated databases and credentials
setup.bat, run.bat            Windows setup and launch
```

## Recommended academic demonstration

1. Open Ontology Explorer as the demo administrator; show real counts and HermiT status.
2. Run the SELECT competency query (21 results), then HAVING prerequisites.
3. In Simulator, leave scores blank, then master FROM/SELECT/COUNT; compare the HAVING path.
4. Sign into the beginner demo and inspect recommendation evidence and the knowledge map.
5. Open WHERE, submit a query without filtering, request hints, then submit an equivalent correct query.
6. Show updated mastery/recommendations and persistence after signing in again.
7. Start a diagnostic and show hints/solutions are blocked. Complete it, then compare a final assessment after study.
8. Show analytics and real-only CSV export, distinguishing simulated data.
9. Present executed tests and limitations. Simulated progress is not measured learning effectiveness.

## Submission archive

Submit `SQLMentor.zip`. Rebuild it after any source changes with:

```bat
python scripts\package_submission.py
```

The archive contains the original ontology, application source, local frontend assets and licences, installation scripts, tests and academic reports. It excludes `.venv`, Git metadata, caches and `instance` (local databases, session key and generated credentials). These local files can remain on your computer for demonstrations. On a new computer, extract the archive and run `setup.bat`, then optionally generate demonstration accounts with `scripts\seed_demo_data.py`; passwords are generated for that installation.
