## Production repository

Rules for the published production/distribution repository - the one other teams read and CI runs in. The working repository is not governed here.

- The initial `main` branch is not a trunk and never carries a release. Every other branch is named by semver, starting at `v1.0.0`, and an addition increments the second digit (`v1.1.0`). Each big release cuts a new branch at the next semver instead of extending one already released.
- Consequence to check before promising any pipeline job will run: the default branch stays empty of code, so a CI rule matching the default branch matches no ref that carries code.
- `README.md` and the ADRs under `docs/adr/` are that repository's source of truth. Update them in the same publish that changes what they describe.
- Baseline packs never cross the boundary; they stay in the working repository.
- Before promoting, publishing, releasing, or advising on that repository, read `{{ref:production-repo-conventions.md}}` in full - branch naming, the CI rule consequence, the README and ADR obligation, and what never crosses.
