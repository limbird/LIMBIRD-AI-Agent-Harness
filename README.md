# LIMBIRD AI Agent Harness

**Md. Selim Azad** · LIMBIRD · v1.0.0

What should an agent do when a tool fails twice? In this small Python project, Qwen selects a calculation and Python controls which records it can read. A failed lookup gets one retry. If that fails too, the harness logs the reason and returns no number.

[Executed Colab notebook](LIMBIRD_AI_Agent_Harness.ipynb) · [Original JSON trace](examples/run_trace.json) · [Test results](docs/RESULTS.md) · [Implementation](harness.py)

![Qwen selects a plan. The harness validates it, reuses session memory, retries a failed lookup once and either calculates a result or stops.](docs/architecture.svg)

## What happened in Colab

One fictional company earned BDT 100 million in revenue in 2024 and BDT 120 million in 2025. Its 2025 net profit was BDT 18 million.

| Question or test | Result | What the trace shows |
| --- | ---: | --- |
| How much did revenue grow? | **20.00%** | The 2024 lookup timed out once and succeeded on attempt two. |
| What was the 2025 net profit margin? | **15.00%** | The harness reused 2025 revenue and fetched only net profit. |
| What if the same lookup fails twice? | **STOPPED** | A fresh session exhausted its retry budget and returned no figure. |

The JSON file covers the first two questions. The separate failure test appears in notebook cell 6. All timeouts were simulated.

## Run the project

### Google Colab

1. Download the [executed notebook](LIMBIRD_AI_Agent_Harness.ipynb) and upload it through **File → Upload notebook** in [Colab](https://colab.research.google.com/). Use a fresh CPU runtime for this demo.
2. Run cells 1–3 to check the ten offline tests. Cells 4–5 load the public model and run both financial questions. The first download is about 1 GB.
3. Run cell 6 with the saved setting of two timeouts. Expect **STOPPED**. Change `simulate_timeouts` to `0` and rerun that cell to get **20.00%** from a different profit of 24 million.
4. Run cell 7 to export the original session. Changing cell 6 leaves that session intact.

The recorded runtime reported a package conflict with Gradio and Diffusers. The demo completed without importing either. See the [environment notes](docs/RESULTS.md#environment) before reusing the runtime.

### Local Python

From the repository root, run the following with Python 3.10 or later. These checks need only the standard library.

```bash
python -m unittest -v
python verify_trace.py
```

For the live model, use a fresh virtual environment with Python 3.12 and run the following commands.

```bash
python -m pip install -r requirements.txt
python demo.py
```

The demo downloads the model on first use and writes a new `run_trace.json` in the working directory. The original Colab file stays in `examples/`.

## How the decisions work

- [planner.py](planner.py) uses [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) to compare next-token scores for a short list of choices. It selects growth, margin or an unsupported request. When two values are missing, it selects the first one to read.
- [harness.py](harness.py) checks each choice, caches successful reads within a session and computes percentages with decimal arithmetic. Only timeouts qualify for a retry.
- [demo.py](demo.py) supplies the expected metric for each example as a check after inference. A mismatch stops the run.
- [verify_trace.py](verify_trace.py) replays the recorded choices offline and checks all eleven events, both answers and both memory snapshots against the original JSON.

## Scope

This is a teaching example with two supported calculations and a fixed fictional dataset. The ten [unit tests](test_harness.py) isolate Python behavior with a test double. Two successful model decisions do not establish accuracy on other questions or reliability on live financial data.
