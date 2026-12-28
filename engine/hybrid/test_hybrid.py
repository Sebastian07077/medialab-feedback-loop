"""python test_hybrid.py   no network, no spending"""
import os
import tempfile
import threading
import unittest

from budget import Gate, Refused, quote
from director import classify
from plan import load, scenario

SHOT = dict(shot="strike", description="punch", purpose="payoff", model="kling4_1080_guided", seconds=3, max_attempts=4, max_spend=3.40, expected_gain="contact", cheaper_option="local shot")


class Budget(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.g = Gate(os.path.join(self.dir.name, "ledger.jsonl"))
        self.sent = 0

    def tearDown(self):
        self.dir.cleanup()

    def send(self):
        self.sent += 1
        return f"take{self.sent}.mp4"

    def open(self, cap=10.0, **kw):
        self.g.approve("ep01", cap, "owner message")
        self.g.plan("ep01", {**SHOT, **kw})

    def test_price_matches_the_test_clip(self):
        self.assertEqual(quote("kling4_1080_guided", 5), 1.41)
        self.assertEqual(quote("kling4_1080_guided", 1), 0.85)      # three second minimum
        with self.assertRaises(Refused):
            quote("wan27_720_guided", 11)

    def test_nothing_runs_without_approval(self):
        with self.assertRaises(Refused):
            self.g.run("ep01", "strike", self.send)
        with self.assertRaises(Refused):
            self.g.approve("ep01", 10, "")
        with self.assertRaises(Refused):
            self.g.plan("ep01", SHOT)
        self.assertEqual(self.sent, 0)

    def test_request_must_be_complete(self):
        self.g.approve("ep01", 10, "owner message")
        with self.assertRaises(Refused):
            self.g.plan("ep01", {**SHOT, "purpose": ""})

    def test_attempt_shot_and_budget_limits(self):
        self.open(max_attempts=2)
        self.g.run("ep01", "strike", self.send)
        self.g.run("ep01", "strike", self.send)
        with self.assertRaises(Refused):
            self.g.run("ep01", "strike", self.send)
        self.g.plan("ep01", {**SHOT, "shot": "b", "max_spend": 0.90})
        self.g.run("ep01", "b", self.send)
        with self.assertRaises(Refused):
            self.g.run("ep01", "b", self.send)
        self.assertEqual(self.sent, 3)

    def test_cap_holds_with_parallel_jobs(self):
        self.open(cap=2.0, max_attempts=20, max_spend=20)
        refused = []

        def job():
            try:
                self.g.run("ep01", "strike", self.send)
            except Refused:
                refused.append(1)
        jobs = [threading.Thread(target=job) for _ in range(12)]
        [j.start() for j in jobs]
        [j.join() for j in jobs]
        self.assertEqual(self.sent, 2)
        self.assertEqual(len(refused), 10)
        self.assertLessEqual(self.g.committed("ep01"), 2.0)

    def test_failed_call_still_counts_until_the_bill_is_checked(self):
        self.open()

        def broken():
            raise RuntimeError("timeout")
        with self.assertRaises(RuntimeError):
            self.g.run("ep01", "strike", broken)
        self.assertEqual(self.g.committed("ep01"), 0.85)
        self.g.correct("ep01", "strike#1", 0, "not on the bill")
        self.assertEqual(self.g.committed("ep01"), 0)

    def test_rejected_takes_stay_in_the_cost(self):
        self.open()
        a, _ = self.g.run("ep01", "strike", self.send)
        self.g.review("ep01", a, False, "face lost for four frames")
        b, _ = self.g.run("ep01", "strike", self.send)
        self.g.review("ep01", b, True, "contact clear, costume right", usable_seconds=2.0)
        s = self.g.summary("ep01")
        self.assertEqual((s["accepted"], s["rejected"], s["committed"], s["usd_per_usable_second"]), (1, 1, 1.7, 0.85))
        with self.assertRaises(Refused):
            self.g.run("ep01", "strike", self.send)

    def test_a_cap_cannot_be_raised_quietly(self):
        self.open()
        with self.assertRaises(Refused):
            self.g.approve("ep01", 100, "owner message")


class Director(unittest.TestCase):
    base = dict(id=1, a=0, b=2, text="x")

    def test_rules(self):
        self.assertEqual(classify({**self.base, "weight": 5})[0], "A")
        self.assertEqual(classify({**self.base, "power": 3, "weight": 5})[0], "B")
        self.assertEqual(classify({**self.base, "contact": 3, "weight": 5})[0], "C")
        self.assertEqual(classify({**self.base, "contact": 3, "weight": 2})[0], "B")
        self.assertEqual(classify({**self.base, "contact": 3, "weight": 5, "words": True})[0], "B")

    def test_episode_one(self):
        ep = load()
        kinds = {s["id"]: classify(s)[0] for s in ep["shots"]}
        for a, b in zip(ep["shots"], ep["shots"][1:]):
            self.assertEqual(a["b"], b["a"])
        for c in ep["clips"]:
            self.assertTrue(any(kinds[i] == "C" for i in c["shots"]), c["id"])
        for cap in (10, 20, 30):
            self.assertLessEqual(scenario(ep, cap)["worst"], cap)


if __name__ == "__main__":
    unittest.main()
