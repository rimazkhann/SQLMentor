# SQLMentor

An ontology-based SQL learning tutor built with Python, Flask, SQLite and OWL. It provides interactive SQL practice, adaptive learning recommendations, progressive hints, assessments and a knowledge map. No external AI API key is required.

## Run locally

Requires Python 3.11+ and Java for HermiT reasoning.

```bat
setup.bat
run.bat
```

Open http://localhost:5000 and register an account.

## Demo accounts

```bat
.venv\Scripts\python.exe scripts\seed_demo_data.py
```

Generated credentials are saved locally in `instance/demo_accounts.json`. Demo records are labelled as simulated.

## Tests

```bat
.venv\Scripts\python.exe -m pytest -q
```

Local databases, credentials and installed dependencies are excluded from Git. Validation scripts save generated reports in `instance/reports`.
