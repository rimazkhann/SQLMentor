# Intelligent reasoning and tutoring

OWL provides classes, exercises, hints and prerequisite assertions. HermiT validates consistency and materialises property inferences. Application algorithms compute learning eligibility and sequences; these pedagogical decisions are not represented as HermiT entailments about student competence.

hasDirectPrerequisite is captured before classification; asserted hasPrerequisite is captured separately. Iterative closure follows both educational relations. DFS detects direct prerequisite cycles; topological DFS places prerequisites before dependents. FROM is foundational. HAVING requires GROUP_BY directly and COUNT, SELECT, FROM indirectly. SELECT has 21 dependents in both HermiT-materialised properties and graph traversal; see reasoning_validation.json.

For the learner's target objective, the engine traverses its prerequisite subgraph, omits mastered concepts and distinguishes assessed weak prerequisites from unknown ones. A concept is eligible when all prerequisites meet the configured threshold. The remaining sequence changes after evidence updates. Access is advisory, so review remains available. Past possible misconception records support additional revision explanations. Exercise choices come from OWL links. Accuracy, assessment and hint evidence affect adaptation through mastery. Each recommendation exposes target, relation, weak/unknown prerequisites, score, threshold, action, exercises and method. Simulator scores never overwrite real evidence.

Mastery = 0.60 practice + 0.30 assessment + 0.10 independence. Practice uses the latest attempt per exercise, allowing revision to supersede early mistakes. Independence is the percentage of attempted exercises whose latest answer is correct without prior hints/solution access. The latest relevant assessment per concept supplies assessment evidence. Missing components are excluded and remaining weights renormalised. No evidence remains NULL/Unassessed. Internal errors, restrictions, timeouts and result limits do not lower mastery. Weights are central experimental parameters, not validated learning measurements.

Classifications: 0–39 Beginner; 40–59 Needs revision; 60–79 Developing; 80–100 Mastered. A small amount of correct evidence can yield a high score: it is not proof of durable knowledge. Hint influence is deliberately small; historical assisted completion may require another exercise to demonstrate independence.

Misconception rules read hasMisconception, errorPattern, feedbackText and indicatesKnowledgeGap. AST checks identify absent assessed structures; SQLite errors can match source patterns. Incorrect results suggest a relevant possible misconception with explicit uncertainty. Confirmed execution errors and possible knowledge gaps remain distinct. No generative API or machine learning model is involved.

```mermaid
flowchart TD
  Goal[Student objective] --> Chain[Ontology prerequisite path]
  Chain --> Evidence[Mastery and misconception evidence]
  Evidence --> State{Evidence state}
  State --> Unknown[Unassessed: seek evidence]
  State --> Weak[Below threshold: revise]
  State --> Strong[Mastered: omit]
  Unknown --> Order[Topological remaining learning sequence]
  Weak --> Order
  Order --> Explain[Explain relationships and actions]
  Explain --> Practice[Student activity]
  Practice --> Evidence
```

```mermaid
sequenceDiagram
  actor Student
  participant UI as Learning workspace
  participant Tutor
  participant OWL as Ontology service
  participant SQL as Isolated evaluator
  participant DB as Learner database
  Student->>UI: Submit SQL
  UI->>Tutor: Authenticated CSRF-protected request
  Tutor->>OWL: Resolve exercise and expected query
  Tutor->>SQL: Evaluate structure and results on two datasets
  SQL-->>Tutor: Correctness or typed error
  Tutor->>OWL: Retrieve possible misconceptions
  Tutor->>DB: Record attempt and update mastery
  Tutor->>OWL: Retrieve prerequisite path
  Tutor-->>UI: Feedback, mastery and next recommendation
```
