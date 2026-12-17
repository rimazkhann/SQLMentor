# System architecture

Jinja HTML, local Tailwind browser runtime and custom responsive CSS form the presentation layer. Vanilla JavaScript connects CodeMirror, Chart.js, Cytoscape and Lucide. Assets/licences are bundled; frontend_assets.json records upstream versions/URLs.

Flask provides authenticated pages and JSON endpoints. A compact routes module groups first-release workflows; services separate substantive algorithms. SQLAlchemy persists learner evidence; educational knowledge remains in OWL. The SQL evaluator never opens the learner database.

```mermaid
flowchart LR
  Browser[Jinja and JavaScript] --> Flask[Flask routes and CSRF]
  Flask --> Auth[Flask-Login and roles]
  Flask --> Tutor[Intelligent tutoring]
  Tutor --> Ontology[Cached Owlready2 ontology]
  Ontology --> HermiT[HermiT OWL reasoner]
  Tutor --> Adaptive[Mastery and adaptation]
  Tutor --> Evaluator[SQLGlot and SQLite evaluator]
  Evaluator --> Practice[(Isolated practice datasets)]
  Flask --> ORM[SQLAlchemy]
  Tutor --> ORM
  ORM --> Learners[(Accounts and learner evidence)]
```

Use cases are a flowchart: Mermaid has no native UML use-case syntax.

```mermaid
flowchart LR
  Student[Student] --> Register[Register and onboard]
  Student --> Assess[Diagnostic and final assessment]
  Student --> Learn[Learn and practise SQL]
  Student --> Hints[Request hints]
  Student --> Explore[Recommendations and knowledge map]
  Student --> Review[Progress and attempts]
  Admin[Administrator] --> Analytics[Student and exercise analytics]
  Admin --> Knowledge[Ontology and reasoning inspection]
  Admin --> Simulate[Hypothetical mastery simulation]
  Admin --> Export[Evaluation export]
```

```mermaid
flowchart TD
  Public[Landing and information] --> Account[Registration and login]
  Account --> Onboard[Profile and objective]
  Onboard --> Diagnostic[Diagnostic assessment]
  Diagnostic --> Dashboard[Personalised dashboard]
  Dashboard --> Lesson[Concept workspace]
  Lesson --> Query[Run and submit SQL]
  Query --> Update[Update mastery and recommendations]
  Update --> Dashboard
  Dashboard --> Final[Final assessment]
  Final --> Results[Comparison and evaluation export]
```
