"""Offline checks. The test double isolates harness behavior from model quality."""
import unittest

from harness import DATA, Harness, calculate


class TestPlanner:
    name = "test double"

    def plan(self, question):
        return question

    def next_read(self, question, missing, memory):
        return missing[0]


def events(report):
    return [row["event"] for row in report["trace"]]


class HarnessTests(unittest.TestCase):
    def test_growth(self):
        self.assertEqual(Harness(TestPlanner()).run("growth")["answer"], "20.00%")

    def test_negative_growth(self):
        self.assertEqual(calculate("growth", dict(DATA, revenue_2025=80)), "-20.00%")

    def test_margin_and_reuse(self):
        agent = Harness(TestPlanner())
        first = agent.run("growth")
        second = agent.run("margin")
        self.assertEqual(second["answer"], "15.00%")
        self.assertIn("memory_hit", events(second))
        self.assertEqual(events(second).count("read_value"), 1)
        self.assertNotIn("net_profit_2025", first["memory"])

    def test_session_isolation(self):
        agent = Harness(TestPlanner())
        agent.run("margin")
        self.assertEqual(Harness(TestPlanner()).memory, {})

    def test_retry(self):
        r = Harness(TestPlanner(), simulate_timeouts=1).run("growth")
        self.assertEqual(events(r)[2:5], ["timeout", "retry", "read_value"])
        self.assertEqual(r["answer"], "20.00%")

    def test_stop_after_second_timeout(self):
        r = Harness(TestPlanner(), simulate_timeouts=2).run("growth")
        self.assertEqual(events(r).count("timeout"), 2)
        self.assertIsNone(r["answer"])
        self.assertEqual(r["memory"], {})

    def test_wrong_plan(self):
        r = Harness(TestPlanner()).run("margin", expected="growth")
        self.assertEqual(events(r), ["plan", "stop"])

    def test_unknown_request(self):
        self.assertEqual(Harness(TestPlanner()).run("other")["status"], "stopped")

    def test_illegal_read(self):
        planner = TestPlanner()
        planner.next_read = lambda *args: "net_profit_2025"
        r = Harness(planner).run("growth")
        self.assertEqual(r["status"], "stopped")
        self.assertEqual(r["memory"], {})

    def test_invalid_inputs(self):
        for data in [{}, dict(DATA, revenue_2024=None), dict(DATA, revenue_2024=0)]:
            with self.subTest(data=data):
                r = Harness(TestPlanner(), data).run("growth")
                self.assertIsNone(r["answer"])
                self.assertNotIn("retry", events(r))


if __name__ == "__main__":
    unittest.main()
