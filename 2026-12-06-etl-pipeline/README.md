# ETL Pipeline

Extract, transform, load with data-quality handling: bad rows are logged and rejected, duplicates are merged via upsert, and re-running the pipeline is safe (idempotent).

```
python etl.py
```
