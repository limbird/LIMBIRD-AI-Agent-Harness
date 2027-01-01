"""Replay the two published Colab decisions with standard Python only."""

import json
from pathlib import Path

from harness import Harness, QUESTIONS
from planner import MODEL_ID, REVISION


class RecordedPlanner:
    """Feed the observed choices into the harness, without model inference."""

    name = MODEL_ID

    def __init__(self, runs):
        self.by_question = {run["question"]: run["trace"] for run in runs}

    def plan(self, question):
        return self.by_question[question][0]["metric"]

    def next_read(self, question, missing, memory):
        return self.by_question[question][1]["field"]


def verify():
    path = Path(__file__).parent / "examples" / "run_trace.json"
    recorded = json.loads(path.read_text(encoding="utf-8"))
    session = Harness(RecordedPlanner(recorded["runs"]), simulate_timeouts=1)
    replay = {"revision": REVISION, "device": "cpu", "runs": []}
    for metric, answer in (("growth", "20.00%"), ("margin", "15.00%")):
        run = session.run(QUESTIONS[metric], expected=metric)
        if run["status"] != "ok" or run["answer"] != answer:
            raise ValueError(f"Unexpected result for {metric}")
        replay["runs"].append(run)
    if replay != recorded:
        raise ValueError("Replay differs from the published Colab trace")
    events = [e["event"] for r in replay["runs"] for e in r["trace"]]
    print(f"PASS | {len(events)} events | {events.count('retry')} retry | "
          f"{events.count('memory_hit')} memory hit | offline replay")


if __name__ == "__main__":
    verify()
