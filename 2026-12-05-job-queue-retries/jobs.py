"""Background job queue with worker threads and exponential-backoff retries."""
import queue
import threading
import time


class JobQueue:
    def __init__(self, workers=2, max_retries=3, base_delay=0.1):
        self.q = queue.Queue()
        self.max_retries, self.base_delay = max_retries, base_delay
        self.results, self.lock = {}, threading.Lock()
        self.threads = [threading.Thread(target=self._work, daemon=True) for _ in range(workers)]
        for t in self.threads:
            t.start()

    def submit(self, job_id, fn, *args):
        self.q.put((job_id, fn, args, 0))

    def _work(self):
        while True:
            job_id, fn, args, attempt = self.q.get()
            try:
                result = ("ok", fn(*args))
            except Exception as exc:
                if attempt < self.max_retries:
                    time.sleep(self.base_delay * 2 ** attempt)
                    self.q.put((job_id, fn, args, attempt + 1))
                    self.q.task_done()
                    continue
                result = ("failed", str(exc))
            with self.lock:
                self.results[job_id] = result
            self.q.task_done()

    def wait(self):
        self.q.join()


if __name__ == "__main__":
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("temporary failure")
        return "done"

    jq = JobQueue()
    jq.submit("a", lambda: 21 * 2)
    jq.submit("b", flaky)
    jq.submit("c", lambda: 1 / 0)
    jq.wait()
    print(jq.results)
