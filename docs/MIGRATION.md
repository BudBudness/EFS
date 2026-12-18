# Repository Migration Record

The repository is being repurposed from Henry's SMC project to EFS — EUR/USD Framework for Structure.

- Existing Git commit history is retained.
- EFS work is isolated on `migration/efs` before promotion.
- No Henry SMC source code, analysis labels, databases, application runtime or decision rules are imported into EFS.
- Historical commits remain available in Git history for traceability; they are not part of the new EFS working tree.
- Promotion to `main` is contingent on verification of the new tree and CI checks.
