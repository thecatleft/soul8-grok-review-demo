# Soul8 × Grok: an independent reviewer for multi-agent work

> **Soul8 is a multi-agent orchestration project that uses Grok as an independent reviewer to catch missed requirements and challenge unsupported assumptions in work produced by other AI agents.**

## Verified live run via Grok CLI

**Status: verified live run via Grok CLI, 2026-12-06, model `grok-4.7`.** The review below was produced by a real Grok call (`grok -p`, signed in to a grok.com account), not by a fixture. `examples/live/review.json` records `"backend": "grok-cli"` and `"mock": false` in its `_meta`.

Follow the chain, no login or API key needed to read it:

1. **Original plan** written by another agent: [`examples/plan.md`](examples/plan.md)
2. **Grok's review** (7 missed requirements, 5 unsupported assumptions, 5 suggested changes): [`examples/live/review.md`](examples/live/review.md) · [`review.json`](examples/live/review.json)
3. **Soul8's decision** (accepted / deferred per change): [`examples/live/decision.json`](examples/live/decision.json) · [`final.md`](examples/live/final.md)

Reproduce (requires `grok login`):

```bash
python3 soul8_grok_review.py --backend grok-cli --model grok-4.7 --out examples/live
```

**One finding, end to end.** The plan assumes "a non-empty `checked` list means the reviewer really inspected those items." Grok flagged this (**A1**, high) and said the evidence needed is a match of each entry to the review input, or a trace that the items were opened before the verdict. It also noted the plan only rejects an empty list and never requires entries to refer to what is under review (**M1**, high). Soul8's rule accepted the matching change **S1** ("define a valid `checked` entry as a reference to an artifact in the review input and reject PASS otherwise") because it addresses a high-severity finding.

**What was and was not changed.** Only the *decision* was recorded. All 5 suggested changes were accepted and none were deferred (every change addressed at least one high or medium finding; the single low finding was covered by S1). The plan body was **not** modified: `final.md` is the original plan with a "Revisions from independent review" section appended, and the accepted changes still have to be written into the plan by its author. "Accepted" here is the output of a fixed rule in [`decide()`](soul8_grok_review.py), not a judgement by Grok or by a second model.

**Caveats.**
- I (the repo author) checked each finding against the plan text and they trace to real gaps in it (no retry cap, no `checked` schema, no accept-path test, no event-log format, an unsupported assumption stated verbatim in the plan). That check is manual and not part of the pipeline.
- One run, one plan, one model: this shows the pipeline works with real Grok output, not how good Grok is as a reviewer. Run-to-run variation was observed (two exploratory runs returned different findings).
- The first attempt failed ("max turns reached") because Grok tried to read the repo. The CLI backend now runs tool-free in an empty folder (`--tools ""`).
- The `xai-api` backend (API key) is implemented but has **not** been run against the live service.

## Earlier mock example (kept for reference)

[`examples/output/`](examples/output/) contains the original **MOCK RUN**: a canned fixture, **not produced by Grok**, stamped as such in every file. It exists to show the pipeline without credentials.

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

Summary of the checked-in **mock** run (not Grok output):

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
python3 -m unittest discover -s tests            # 9 tests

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
| `grok-cli` backend | **verified live** on 2026-12-06 with `grok-4.7` (tool-free, read-only call) |
| `xai-api` backend | implemented; **not verified against the live service** (no API key was used). Failure path (no key) is verified |
| Soul8 executor adapter for the `grok` CLI | implemented in the main (private) executor; the same CLI call pattern is verified here, but the adapter itself has not yet been run through the executor, so Grok is not yet marked "verified" for automatic team assignment |

## Roadmap

1. Verify the `xai-api` backend with a real API key (the `grok-cli` backend is already verified).
2. Compare Grok's findings with same-vendor review on the same plans (does a different vendor catch more?).
3. Let the Soul8 head agent pick Grok as a reviewer automatically once the model passes the live verification check.
4. Add an optional web-search mode for fact-checking plans that cite external requirements.

## About Soul8

Soul8 Lite runs projects from planning to development to review on a single always-on machine, with a human deciding only what must be human. The full executor is not published here; this repository contains only the standalone Grok review demo.
