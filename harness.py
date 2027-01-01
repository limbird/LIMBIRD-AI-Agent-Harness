"""LIMBIRD AI Agent Harness. All amounts are fictional, in BDT millions."""

from decimal import Decimal, ROUND_HALF_UP


DATA = {"revenue_2024": 100, "revenue_2025": 120, "net_profit_2025": 18}
PLANS = {
    "growth": ("revenue_2024", "revenue_2025"),
    "margin": ("net_profit_2025", "revenue_2025"),
}
QUESTIONS = {
    "growth": "What was the year-over-year revenue growth rate?",
    "margin": "What was the net profit margin for the current year?",
}


def calculate(metric, values):
    """The host owns the arithmetic. The model never supplies the numbers."""
    x, y = (Decimal(str(values[k])) for k in PLANS[metric])
    numerator, base = (y - x, x) if metric == "growth" else (x, y)
    if base == 0:
        raise ValueError("Zero denominator")
    result = (100 * numerator / base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{result}%"


class Harness:
    """One session holds a private copy of one company's records."""

    def __init__(self, planner, data=None, simulate_timeouts=0):
        self.planner = planner
        self._data = dict(DATA if data is None else data)
        self.memory = {}
        self.timeouts_left = simulate_timeouts

    def read_value(self, field):
        if self.timeouts_left > 0:
            self.timeouts_left -= 1
            raise TimeoutError("Simulated timeout")
        if field not in self._data:
            raise ValueError(f"Missing field: {field}")
        value = self._data[field]
        if type(value) is not int:
            raise ValueError("Expected whole BDT millions")
        return value

    def run(self, question, expected=None):
        events = []

        def log(event, **details):
            events.append({"step": len(events) + 1, "event": event, **details})

        def result(status, answer=None):
            return dict(question=question, planner=self.planner.name, status=status,
                        answer=answer, trace=events, memory=dict(self.memory))

        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 240:
            log("stop", reason="Enter a question of 1 to 240 characters")
            return result("stopped")
        metric = self.planner.plan(question)
        log("plan", metric=metric)
        if metric not in PLANS or (expected is not None and metric != expected):
            log("stop", reason="Unsupported or unexpected plan")
            return result("stopped")

        fields = PLANS[metric]
        for key in fields:
            if key in self.memory:
                log("memory_hit", field=key, value=self.memory[key])

        # At most two lookups. Recompute legal actions after each observation.
        for _ in range(len(fields)):
            missing = [k for k in fields if k not in self.memory]
            if not missing:
                break
            if len(missing) > 1:
                key = self.planner.next_read(question, missing.copy(), self.memory.copy())
                log("choose_read", field=key)
            else:
                key = missing[0]
            if key not in missing:
                log("stop", reason="Read outside the current plan")
                return result("stopped")

            for attempt in (1, 2):
                try:
                    value = self.read_value(key)
                except TimeoutError:
                    log("timeout", field=key, attempt=attempt, simulated=True)
                    if attempt == 2:
                        log("stop", reason="Retry budget exhausted")
                        return result("stopped")
                    log("retry", field=key)
                except ValueError as error:
                    log("stop", reason=str(error))
                    return result("stopped")
                else:
                    self.memory[key] = value
                    log("read_value", field=key, value=value, attempt=attempt)
                    break

        try:
            answer = calculate(metric, self.memory)
        except ValueError as error:
            log("stop", reason=str(error))
            return result("stopped")
        log("calculate", metric=metric, answer=answer)
        return result("ok", answer)


def show(report):
    print(report["question"])
    for entry in report["trace"]:
        details = "  ".join(f"{k}={v}" for k, v in entry.items()
                            if k not in ("step", "event"))
        print(f'{entry["step"]:02}  {entry["event"]:<13} {details}')
    print("Result:", report["answer"] or "STOPPED", "\n")
