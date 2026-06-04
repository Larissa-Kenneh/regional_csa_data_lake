Regional CSA Data Lake

This repository implements a medallion architecture prototype (Bronze / Silver / Gold).

Branch workflow

- See `CONTRIBUTING.md` for the branch-based workflow and helper script at `scripts/git/create_feature_branch.ps1`.

Quick start

```bash
python scripts/ingest_to_bronze.py
python scripts/process_lake.py
```
