import unittest

from plan import decide


class RecoveryTests(unittest.TestCase):
    def test_stored_state_controls_replay(self):
        for first, delay in [(None, None), (0, 100), (10, 0)]:
            for state, expected in [("pending", "SEND"), ("uncertain", "HOLD")]:
                job = dict(state=state, first=first, ttl=1, delay=delay)
                with self.subTest(job=job):
                    self.assertEqual(decide(job, 10), expected)

    def test_retry_at_expiry_and_on_either_side(self):
        for now, delay, expected in [
            (125, 4, "SEND"),
            (125, 5, "HOLD"),
            (125, 6, "HOLD"),
            (130, 0, "HOLD"),
            (131, 0, "HOLD"),
        ]:
            job = dict(state="retry", first=100, ttl=30, delay=delay)
            with self.subTest(now=now, delay=delay):
                self.assertEqual(decide(job, now), expected)

    def test_retry_needs_both_bounds(self):
        for first, delay in [(None, 0), (0, None), (None, None)]:
            job = dict(state="retry", first=first, ttl=10**12, delay=delay)
            with self.subTest(job=job):
                self.assertEqual(decide(job, 0), "HOLD")

    def test_retry_against_all_small_bounded_histories(self):
        # A missed attempt is always safe. For possible prior acceptances,
        # enumerate every pair of printer times and look for a duplicate.
        for now in range(5):
            for first in range(now + 1):
                for ttl in range(1, 6):
                    for delay in range(5):
                        job = dict(state="retry", first=first, ttl=ttl, delay=delay)
                        duplicate_possible = any(
                            processed - accepted >= ttl
                            for accepted in range(first, now + 1)
                            for processed in range(now, now + delay + 1)
                        )
                        with self.subTest(job=job, now=now):
                            expected = "HOLD" if duplicate_possible else "SEND"
                            self.assertEqual(decide(job, now), expected)


if __name__ == "__main__":
    unittest.main()
