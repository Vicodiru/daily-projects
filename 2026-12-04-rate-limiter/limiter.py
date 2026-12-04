"""Token-bucket rate limiter (standard library only)."""
import time


class TokenBucket:
    def __init__(self, capacity: int, refill_per_sec: float, clock=time.monotonic):
        self.capacity = capacity
        self.refill = refill_per_sec
        self.clock = clock
        self.tokens = float(capacity)
        self.last = clock()

    def allow(self, cost: int = 1) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.refill)
        self.last = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


if __name__ == "__main__":
    bucket = TokenBucket(capacity=3, refill_per_sec=1)
    print([bucket.allow() for _ in range(5)])
