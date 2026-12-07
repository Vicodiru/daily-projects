import unittest

from cache import TTLCache


class TestCache(unittest.TestCase):
    def test_evicts_least_recently_used(self):
        c = TTLCache(capacity=2, ttl=100)
        c.set("a", 1); c.set("b", 2); c.get("a"); c.set("c", 3)
        self.assertIsNone(c.get("b"))
        self.assertEqual(c.get("a"), 1)

    def test_expires(self):
        t = [0]
        c = TTLCache(ttl=5, clock=lambda: t[0])
        c.set("x", 1)
        t[0] = 6
        self.assertIsNone(c.get("x"))


if __name__ == "__main__":
    unittest.main()
