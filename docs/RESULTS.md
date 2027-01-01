# Test results · v1.0.0

[Project overview](../README.md) · [Executed notebook](../LIMBIRD_AI_Agent_Harness.ipynb) · [Colab trace](../examples/run_trace.json)

## What was verified

The two exported answers and all 11 trace events match the displayed Colab output. A separate CPU run using the pinned Qwen model reproduced the complete JSON object, including both session snapshots. The offline replay also matched.

| Case | Expected behavior | Observed result | Evidence |
| --- | --- | --- | --- |
| Growth after a timeout | (120 − 100) ÷ 100 × 100 | 20.00%, one retry | JSON run 1, steps 3–7 |
| Margin in the same session | 18 ÷ 120 × 100 | 15.00%, one memory hit | JSON run 2, steps 2–4 |
| New profit of 24, no timeout | 24 ÷ 120 × 100 | 20.00% | Separate CPU check with cell 6 set to zero timeouts |
| Two timeouts in a new session | Stop after attempt two | STOPPED, no answer | Saved notebook cell 6 and separate CPU check |

**Reading the trace.** The first question made three read attempts, including one simulated failure. The second made one read attempt. The `memory_hit` came from the successful 2025 revenue lookup in the first question. Each question has its own step numbers.

Cell 7 exports the two runs from cell 5. The altered profit and failure cases use their own sessions. The saved cell 6 shows the last run, with two simulated timeouts.

## Unit tests

The [test suite](../test_harness.py) passed **10 of 10** tests in Colab in 0.011 seconds. That duration covers the offline tests only. All ten also passed during release verification.

| Test | Behavior checked |
| --- | --- |
| `test_growth` | Computes 20% growth. |
| `test_negative_growth` | Preserves the sign of a decline. |
| `test_margin_and_reuse` | Reuses revenue, reads profit once and preserves the earlier snapshot. |
| `test_session_isolation` | A fresh session starts with empty memory. |
| `test_retry` | Recovers from the first timeout. |
| `test_stop_after_second_timeout` | Returns no answer after a second timeout. |
| `test_wrong_plan` | Stops when the chosen metric differs from the intended one. |
| `test_unknown_request` | Rejects a plan outside the supported set. |
| `test_illegal_read` | Rejects a field outside the active plan. |
| `test_invalid_inputs` | Stops on missing data, invalid values or a zero denominator. |

## Environment

| Component | Recorded value |
| --- | --- |
| Colab | Python 3.13.18, CPU |
| Local reproduction | Python 3.12, CPU, PyTorch 2.8.0 |
| Model | Qwen/Qwen2.5-0.5B-Instruct |
| Revision | `7ae557604adf67be50417f59c2c2f167def9a775` |
| Transformers | 4.57.6 pinned in the installation cell |
| Colab trace SHA-256 | `773787e7bd76243a9c8ecb8c77c153b1f089cb645d0915da2e584a615fc56881` |

In the recorded Colab session, pip reported that `huggingface-hub 0.36.2` was incompatible with the preinstalled Diffusers 0.43.0, Gradio 6.33.1 and Gradio Client 2.7.2. Those packages were unused. The public model loaded on CPU despite the missing Hugging Face token and Triton warnings. Use a dedicated runtime for this example and a separate environment for applications that need those packages.

## Reproducibility and limits

The publication copy keeps all seven code cells and the observed test, model, calculation, failure and export outputs. It omits Colab widget state, download progress, setup warnings and transient session metadata. The introduction to cell 6 describes the final timeout setting. The Colab JSON is unchanged.

The model ranks actions from a short menu. The harness validates those choices against fixed rules. Because the demo checks the intended metric, an incorrect model selection can stop the run. These examples test specific control paths and do not measure general model quality.
