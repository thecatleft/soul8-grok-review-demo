# Soul8 × Grok: an independent reviewer for multi-agent work

> **Soul8 is a multi-agent orchestration project that uses Grok as an independent reviewer to catch missed requirements and challenge unsupported assumptions in work produced by other AI agents.**

**Status of this demo (read first):** the pipeline below runs end to end and is tested. The checked-in example output is a **MOCK RUN**: it was produced from a canned fixture, **not by Grok**, because no xAI credentials were available on the machine that built this repo. The live Grok paths are implemented but **have not been run against the real service yet**. Every output file says so.

## The problem

Soul8 connects several AI tools (Codex, Claude Code, Antigravity, and now Grok) so they can split a task and check each other. A recurring failure in multi-agent setups is the *self-approving loop*: the agent that wrote a plan (or a close relative of its model) also reviews it, and returns "looks good" in seconds without naming what it looked at. Missed requirements and unsupported assumptions then flow straight into the next step.

Soul8's rules already forbid the author from approving its own work and require the developer and reviewer to come from different model families. This demo adds a model from a different vendor, Grok, as the reviewer, and keeps the **final decision** in plain code so no model can talk its way past it.

## What Grok does here

1. Receives a plan written by another agent ([`examples/plan.md`](examples/plan.md)), treated strictly as data.
2. Returns a structured review: **missed requirements**, **unsupported assumptions** (with the evidence that would settle each), and **suggested changes**, each finding rated `high | medium | low`.
3. Is not allowed to approve while listing findings, or to cite findings that do not exist. Malformed output is rejected, not repaired.

What Grok does **not** do: write code, rewrite the plan, or make the final call.

## How the review is used (the final decision)

[`decide()`](soul8_grok_review.py) is deterministic and involves no second model:

- A suggested change is **accepted** if it addresses at least one `high` or `medium` finding; otherwise it is **deferred** (recorded, not applied).
- Any `high` finding makes the outcome `REVISED_HIGH_RISK_FINDINGS`; only medium makes it `REVISED`; nothing actionable gives `APPROVED_AS_IS`.
- The result is written next to the original plan; the plan's author still has to apply the accepted changes.

## See the demo result (no login, no API key)

- Original plan: [`examples/plan.md`](examples/plan.md)
- Review: [`examples/output/review.md`](examples/output/review.md) · raw JSON: [`review.json`](examples/output/review.json)
- Final decision: [`examples/output/final.md`](examples/output/final.md) · [`decision.json`](examples/output/decision.json)

Summary of the checked-in **mock** run:

| Finding | Severity | Decision |
|---|---|---|
| M1 Document-project path not covered | high | S1 accepted |
| A1 A non-empty `checked` list does not prove inspection | high | S4 accepted |
| M2 Whitespace-only / non-list values untested | medium | S2 accepted |
| A2 "Models will follow the format" is untested | medium | S4 accepted |
| M3 Old test fixtures not updated | low | S3 deferred |

The example plan is a real draft from this project (requiring evidence for `PASS` verdicts); the mock review is illustrative.

## Run it

Requires Python 3.9+, standard library only.

```bash
python3 soul8_grok_review.py                     # mock run, no credentials needed
python3 -m unittest discover -s tests            # 8 tests

export XAI_API_KEY=...                           # your own key
python3 soul8_grok_review.py --backend xai-api   # live: xAI chat completions API
python3 soul8_grok_review.py --backend grok-cli  # live: the `grok` CLI (`grok login` or XAI_API_KEY)
```

A live backend that cannot run (no key, not signed in, bad output) **exits with an error** and never falls back to mock data, so mock output cannot be mistaken for a real review.

## Implementation status

| Piece | State |
|---|---|
| Structured review schema and strict validation | done, tested |
| Deterministic accept/defer decision and outputs | done, tested |
| Mock backend with MOCK stamp on every output | done, tested |
| `grok-cli` / `xai-api` backends | implemented; **not verified against the live service** (no credentials on the build machine). Failure paths (no key, not signed in) are verified |
| Soul8 executor adapter for the `grok` CLI | implemented in the main (private) executor, flags accepted by the CLI; **no real model call made yet**, so Grok is not yet marked "verified" for automatic team assignment |

## Roadmap

1. Run the live backends with a real key and replace the mock example with real output.
2. Compare Grok's findings with same-vendor review on the same plans (does a different vendor catch more?).
3. Let the Soul8 head agent pick Grok as a reviewer automatically once the model passes the live verification check.
4. Add an optional web-search mode for fact-checking plans that cite external requirements.

## About Soul8

Soul8 Lite runs projects from planning to development to review on a single always-on machine, with a human deciding only what must be human. The full executor is not published here; this repository contains only the standalone Grok review demo.
