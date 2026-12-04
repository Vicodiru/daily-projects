import unittest

from limiter import TokenBucket


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class TestBucket(unittest.TestCase):
    def test_blocks_after_capacity(self):
        b = TokenBucket(2, 1, FakeClock())
        self.assertEqual([b.allow(), b.allow(), b.allow()], [True, True, False])

    def test_refills_over_time(self):
        clock = FakeClock()
        b = TokenBucket(1, 1, clock)
        self.assertTrue(b.allow())
        self.assertFalse(b.allow())
        clock.t += 1.0
        self.assertTrue(b.allow())


if __name__ == "__main__":
    unittest.main()
