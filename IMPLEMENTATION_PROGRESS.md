# SQLMentor implementation progress

Completed phases: ontology analysis; Flask/auth/database foundation; Owlready2/HermiT integration; SQL learning/evaluation; adaptive/mastery/misconception/hint services; assessments and visualisations; administration/export; automated testing, browser inspection and documentation.

Verification: 201 tests pass; HermiT active; 46/46 reference queries pass on two datasets; setup.bat exits 0; run.bat launches the app; desktop/mobile/dark-mode and real SQL submission inspected. The test suite can be rerun with Pytest.

Decisions: preserve root SQLMentor.owl; use full IRIs in learner records; cache a World per app; distinguish HermiT inference from application pedagogy; latest-practice evidence permits recovery; renormalise missing components; gate source solution hints; atomic formal assessments; readiness is advisory; exclude flagged demos from real-only evaluation exports. Git initialised without a commit.

Remaining optional/deployment work: built-in standard SUS questionnaire, production migrations/recovery/shared rate limiting, compiled Tailwind, CodeMirror 6, wider device/accessibility evaluation and empirical research calibration. These are explicitly not claimed as implemented; these remain outside the current implementation.

Submission cleanup (17 December 2026): removed unused imports/dead parsing code and 16 generated cache/test directories. Revalidated all 201 tests. Added scripts/package_submission.py and rebuilt SQLMentor.zip with source, ontology, assets/licences, tests and reports; local databases, credentials and installed dependencies are excluded.

Repository simplification: removed docs at the user's request, shortened README, retained the original ontology checksum at the root, and redirected generated reports to ignored instance/reports.
