# Actual test report

Latest regression executed 17 December 2026 (Europe/London), after submission cleanup.

**201 passed, 0 failed, 0 errors, 0 skipped.** Pytest wall time: 41.31 seconds. JUnit recorded suite time: 41.312 seconds.

Environment: Windows, Python 3.13.3, Java 23.0.1. Exact tested dependencies: requirements-lock.txt.

| Test module | Executed cases |
|---|---:|
| test_adaptive_learning | 8 |
| test_application | 63 |
| test_ontology | 50 |
| test_query_evaluator | 80 |

Command:

```bat
.venv\Scripts\python.exe -m pytest -q --basetemp=instance/test-tmp-submission --junitxml=docs/test_results.xml
```

Raw output: pytest_output.txt. Structured evidence: test_results.xml. The sandbox initially blocked pytest temporary-directory ACLs; the successful final execution used a permission-approved run with isolated workspace test databases. Earlier unsuccessful runs exposed and led to fixes for an authorizer overrestriction, SQLAlchemy field shadowing, assessment transaction handling and trailing SQL comments. Only the final executed results above are described as passing.

## Separate integration validation

- HermiT ran successfully, without fallback, against the original ontology.
- All asserted inventory counts match the specification: 14 classes, 257 individuals, 11 object properties, 13 data properties, 1,838 triples, 23 concepts, 46 exercises, 138 hints, 23 misconceptions, 23 resources.
- SELECT prerequisite competency query: 21 dependents in both HermiT property materialisation and application traversal.
- HAVING closure: GROUP_BY, COUNT, SELECT, FROM. No prerequisite cycles.
- All 46 reference answers pass against both base and validation datasets; exercise_validation.json records outcomes. Base-query timing median: 1.332 ms; maximum: 5.824 ms. These are local validation timings, not a production benchmark.
- Original OWL SHA-256 matches the preserved hash.
- setup.bat executed end to end with exit code 0, including dependency bootstrap, initialisation, HermiT validation and exercise validation.
- run.bat launched the local application successfully at http://localhost:5000.
- Python compileall and Node syntax checking completed successfully.

## Browser verification

Inspected landing page and learner dashboard at desktop width (1440 px) and learning layout at mobile width (390 px). Executed real playground SQL and displayed 12 student rows. Rendered the ontology graph and used inferred-edge toggle without console errors. Submitted a correct HAVING query with a trailing comment: four result rows, correct feedback, 100% current mastery and a live next-step recommendation appeared. Verified dark theme and restored light theme/default browser sizing. Saved workspace-preview.png as demonstration-only UI evidence.

Automated coverage includes every source expected query, alternative filters/aliases, ordering, duplicates/NULLs/empty results, structure usage, restricted SQL, timeouts, row limits, authentication, CSRF, roles, account registration, assessment scoring/rollback, hints/solution gating, persistence, hypothetical profile adaptation and CSV access. Browser inspection complements the Flask client tests; it is not comprehensive accessibility or cross-browser certification.

No participant learning-effectiveness results or SUS scores have been fabricated. Synthetic demo records are explicitly labelled and excluded from real-only export.

## Submission cleanup validation

All 201 tests pass after removing unused imports and an unused reference-query parsing block. Python source parsing and JavaScript syntax checks also pass. Disposable pytest databases and Python caches were deleted after the test run. The source submission archive excludes the local virtual environment, Git metadata, live databases, generated passwords and session secret. The original OWL, functional source, tests, licences and academic evidence are retained.
