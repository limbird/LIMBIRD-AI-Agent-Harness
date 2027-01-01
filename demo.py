"""Run the same two questions as the Colab notebook."""
import json
from pathlib import Path

from harness import Harness, QUESTIONS, show
from planner import QwenPlanner, REVISION


def run_demo(planner):
    session = Harness(planner, simulate_timeouts=1)
    growth = session.run(QUESTIONS["growth"], expected="growth")
    margin = session.run(QUESTIONS["margin"], expected="margin")
    show(growth)
    show(margin)
    assert growth["answer"] == "20.00%", "Check the growth trace"
    assert margin["answer"] == "15.00%", "Check the margin trace"
    assert sum(e["event"] == "retry" for e in growth["trace"]) == 1
    assert any(e["event"] == "memory_hit" and e["field"] == "revenue_2025"
               for e in margin["trace"])
    print("PASS | 20.00% growth | 15.00% margin | 1 retry | 1 memory hit")
    return {"revision": REVISION, "device": planner.device, "runs": [growth, margin]}


if __name__ == "__main__":
    report = run_demo(QwenPlanner())
    Path("run_trace.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
