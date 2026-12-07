"""LRU cache with per-entry TTL (standard library only)."""
import time
from collections import OrderedDict


class TTLCache:
    def __init__(self, capacity=128, ttl=60, clock=time.monotonic):
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.data = OrderedDict()

    def get(self, key, default=None):
        item = self.data.get(key)
        if item is None:
            return default
        value, expires = item
        if self.clock() >= expires:
            del self.data[key]
            return default
        self.data.move_to_end(key)
        return value

    def set(self, key, value):
        self.data[key] = (value, self.clock() + self.ttl)
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)
