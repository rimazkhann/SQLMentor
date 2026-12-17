# Database design

Accounts/progress are separate from practice SQL. Flask-SQLAlchemy creates the schema on initialisation. This first release has no historical production migration chain; future schema changes require reviewed migrations/backups. A development field was renamed from query to sql_text to avoid shadowing SQLAlchemy's query interface.

User stores hashed credentials, role, onboarding, objective and demo flag. Attempt stores full exercise/concept IRIs, SQL, outcome, feedback, milliseconds and optional assessment ID. Mastery is unique per user/concept and stores score and components. Assessment holds kind, item responses, score and completion. HintUsage holds level, exercise IRI, prior attempt count and timestamp. MisconceptionEvent links source IRI and uncertain evidence. Activity stores active-tab heartbeats. RecommendationLog stores viewed recommendation evidence. Feedback stores a custom ease-of-use rating/comments, not SUS.

```mermaid
erDiagram
  USER ||--o{ ATTEMPT : submits
  USER ||--o{ MASTERY : demonstrates
  USER ||--o{ ASSESSMENT : completes
  USER ||--o{ HINT_USAGE : requests
  USER ||--o{ ACTIVITY : records
  USER ||--o{ RECOMMENDATION_LOG : views
  USER ||--o{ FEEDBACK : provides
  USER ||--o{ MISCONCEPTION_EVENT : exhibits
  ASSESSMENT ||--o{ ATTEMPT : contains
  ATTEMPT ||--o{ MISCONCEPTION_EVENT : suggests
  USER { int id PK string email string password_hash string role boolean demo }
  ATTEMPT { int id PK int user_id FK string exercise_iri string concept_iri text sql_text boolean correct }
  MASTERY { int id PK int user_id FK string concept_iri float score json evidence }
  ASSESSMENT { int id PK int user_id FK string kind float score json responses boolean completed }
```

Practice schema comes from inspected expectedQuery values: students(id,name,age,course_id) and courses(id,name); course_id references courses.id. Synthetic data includes duplicate ages/names, NULL age, unassigned students and an empty course. The base has 12 students/4 courses. The second adds two students and changes an age. These are educational data, not participant evidence.

`database/init_db.py` creates absent practice databases without overwriting existing ones. Schema/seed SQL reproduce the base. When changing practice data, version and regenerate both practice files with the server stopped. Preserve real application data; student SQL never executes against sqlmentor.db.
