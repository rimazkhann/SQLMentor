# SQL evaluation and security

[SQLGlot](https://sqlglot.com/sqlglot.html) parses the SQLite dialect. Input is restricted to one SELECT/read-only compound query or CTE, 10,000 characters, no mutation ASTs or database-qualified tables. SQLite URI mode=ro, disabled extensions and an authorizer permit only students/courses, query actions and approved standard functions. Application records, system tables, file functions, ATTACH and PRAGMA are unavailable. SQLite reports a NULL database name for some empty-column COUNT reads; that narrow callback is permitted only for the known tables.

A one-second progress-handler deadline is checked every 1,000 VM instructions. Fetches are capped at 500 rows; overflow is reported rather than silently truncated for grading. Recursive CTEs and expensive joins are interrupted. Input length and recursion-error handling constrain parser complexity. A separate worker process with OS memory limits would improve production isolation.

Expected queries come server-side from OWL. Submitted and reference queries run on two deterministic datasets. Unordered results compare as multisets, retaining duplicates; requiresOrdering enables ordered comparison. Aliases are ignored; column count and positional values matter. NULL is preserved; numbers are rounded to seven decimals. Empty-set comparison cannot establish projected column types.

Assessed constructs must occur in the AST, including DISTINCT/CTE/SUBQUERY/GROUP BY/HAVING. JOIN exercises require an ON condition and the appropriate join type. This reduces accidental matches but is not a formal semantic-equivalence proof; decorative unused constructs can still fool finite tests.

Outcomes: correct, incorrect_result, missing_concept, syntax_error (including missing schema names), restricted_operation, timeout, result_limit and internal_error. Reference failures are internal and do not lower mastery. Student JSON never serialises expectedQuery. Explicit solution requests are authenticated/logged and forbidden during active assessments. Source inspection is administrator-only.

Werkzeug hashes passwords; Flask-Login manages sessions. Cookies are HttpOnly/SameSite=Lax; Flask-WTF CSRF protects forms/JSON mutations. Identity and grades come from server state. Jinja autoescaping and escaped JS output protect displayed SQL. Session-level login backoff is included; production needs shared per-IP/account limiting, HTTPS, WSGI hosting and backups. No public administrator promotion exists. Private keys, databases and demo passwords are Git-ignored.

```mermaid
flowchart TD
  Input[Untrusted SQL] --> Parse[Length and SQLGlot AST validation]
  Parse -->|Rejected| Restriction[Typed restriction or syntax error]
  Parse --> Execute[Read-only SQLite and deadline]
  Execute --> Expected[Retrieve expected query from OWL]
  Expected --> Compare[Multiset or ordered comparison on two datasets]
  Compare --> Structure[Check assessed SQL structure]
  Structure --> Feedback[Typed feedback and possible misconception]
  Feedback --> Record[Persist learner evidence]
```
