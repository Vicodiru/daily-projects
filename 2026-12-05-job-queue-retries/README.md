# Job Queue with Retries

A tiny in-process task queue: worker threads, exponential backoff on failure, and a final "failed" state after max retries. Mirrors the core idea behind Celery/RQ.

```
python jobs.py
```
