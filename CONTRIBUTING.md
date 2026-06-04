Branch-Based Workflow (Git Flow-lite)

Overview
- Main branches:
  - `main` — Production-ready code.
  - `develop` — Integration branch for features; latest development changes.
- Supporting branches:
  - `feature/<name>` — New features or tasks. Branch off `develop`.
  - `release/<version>` — Stabilize and prepare a release from `develop`.
  - `hotfix/<name>` — Quick fixes branched from `main` and merged back into both `main` and `develop`.

Branch naming
- Use kebab or underscore separators (e.g., `feature/data-ingest` or `feature_data_ingest`).

Typical workflow
1. Update local references:

```bash
# fetch updates
git fetch --all
# ensure develop exists locally
git checkout develop || git checkout -b develop origin/develop
git pull
```

2. Create a feature branch from `develop`:

```bash
git checkout develop
git pull
git checkout -b feature/<short-description>
```

3. Work, commit locally, and push often:

```bash
git add .
git commit -m "feat: add telemetry ingest"
git push -u origin feature/<short-description>
```

4. Open a Pull Request from `feature/<name>` into `develop`. After review and merge, delete the remote feature branch.

Releases & hotfixes
- Create `release/<version>` from `develop` to stabilize, then merge into `main` and tag.
- For urgent fixes, create `hotfix/<name>` from `main`, then merge to both `main` and `develop`.

PR and commit message conventions
- Use conventional commits style briefly (e.g., `feat:`, `fix:`, `docs:`).

Notes
- Keep binary and generated data out of Git — see `.gitignore`.
- If your repo has CI, configure branch protections on `main` and `develop` as desired.
