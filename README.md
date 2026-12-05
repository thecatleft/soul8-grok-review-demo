# Soul8 × Grok: an independent reviewer for multi-agent work

> **Soul8 is a multi-agent orchestration project that uses Grok as an independent reviewer to catch missed requirements and challenge unsupported assumptions in work produced by other AI agents.**

## At a glance

- **The problem.** In multi-agent setups the agent that wrote a plan (or a close relative of its model) often reviews it too, and answers "looks good" in seconds without saying what it looked at. Missed requirements and unsupported assumptions then flow into the next step. Soul8 forbids authors from approving their own work and requires developer and reviewer to come from different model families.
- **What Grok does.** Grok reads a plan written by another agent and returns a structured review: missed requirements, unsupported assumptions (with the evidence that would settle each) and suggested changes, each rated `high | medium | low`. It does not write code, rewrite the plan or make the final call.
- **What Soul8 does with it.** A fixed rule in plain code (no second model) accepts or defers each suggested change and records the decision.
- **Result.** A real Grok call reviewed a real plan from this project on 2026-12-06: 7 missed requirements, 5 unsupported assumptions, 5 suggested changes, all accepted. Details below.

## Verified live run via Grok CLI

**Status: verified live run via Grok CLI, 2026-12-06, model `grok-4.7`.** The review was produced by a real Grok call (`grok -p`, signed in to a grok.com account), not by a fixture. `examples/live/review.json` records `"backend": "grok-cli"` and `"mock": false` in its `_meta`.

Follow the chain (no login or API key needed to read it):

1. **Original plan**, written by another agent: [`examples/plan.md`](examples/plan.md)
2. **Grok's review:** [`examples/live/review.md`](examples/live/review.md) · [`review.json`](examples/live/review.json)
3. **Soul8's decision:** [`examples/live/decision.json`](examples/live/decision.json) · [`final.md`](examples/live/final.md)

Reproduce (requires `grok login`):

```bash
python3 soul8_grok_review.py --backend grok-cli --model grok-4.7 --out examples/live
```

**One finding, end to end.** The plan assumes "a non-empty `checked` list means the reviewer really inspected those items." Grok flagged this (**A1**, high), saying the evidence needed is a match of each entry to the review input, or a trace that the items were opened before the verdict. It also noted that the plan only rejects an empty list and never requires entries to refer to what is under review (**M1**, high). Soul8's rule accepted the matching change **S1** ("define a valid `checked` entry as a reference to an artifact in the review input and reject PASS otherwise") because it addresses a high-severity finding.

**What was and was not changed.** Only the *decision* was recorded. All 5 suggested changes were accepted and none were deferred (each addressed at least one high or medium finding; the single low finding was covered by S1). The plan body was **not** modified: `final.md` is the original plan with a "Revisions from independent review" section appended, and the plan's author still has to apply the accepted changes. "Accepted" is the output of the fixed rule in [`decide()`](soul8_grok_review.py), not a judgement by Grok or by another model.

**Caveats.**
- The repo author checked each finding against the plan text by hand. They trace to real gaps in it (no retry cap, no `checked` schema, no accept-path test, no event-log format, and an unsupported assumption stated verbatim in the plan). This check is not part of the pipeline.
- One run, one plan, one model. It shows the pipeline works on real Grok output, not how good Grok is as a reviewer. Two exploratory runs returned different findings, so expect run-to-run variation.
- The first attempt failed ("max turns reached") because Grok tried to read the repository. The CLI backend now runs tool-free in an empty folder (`--tools ""`).
- The `xai-api` backend (API key) is implemented but has **not** been run against the live service.

## How the decision works

[`decide()`](soul8_grok_review.py) is deterministic:

- A suggested change is **accepted** if it addresses at least one `high` or `medium` finding; otherwise it is **deferred** (recorded, not applied).
- Any `high` finding gives the outcome `REVISED_HIGH_RISK_FINDINGS`; medium only gives `REVISED`; nothing actionable gives `APPROVED_AS_IS`.
- Malformed reviews are rejected, not repaired: approving while listing findings, citing findings that do not exist, or missing fields.

## Run it

Requires Python 3.9+, standard library only.

```bash
python3 soul8_grok_review.py                     # mock run, no credentials needed
python3 -m unittest discover -s tests            # 9 tests

python3 soul8_grok_review.py --backend grok-cli  # live: the `grok` CLI (`grok login` or XAI_API_KEY)
export XAI_API_KEY=...                           # your own key
python3 soul8_grok_review.py --backend xai-api   # live: xAI chat completions API (not yet verified)
```

A live backend that cannot run (no key, not signed in, bad output) **exits with an error** and never falls back to mock data, so mock output cannot be mistaken for a real review.

## Implementation status

| Piece | State |
|---|---|
| Structured review schema and strict validation | done, tested |
| Deterministic accept/defer decision and outputs | done, tested |
| Mock backend, stamped MOCK in every output | done, tested |
| `grok-cli` backend | **verified live**, 2026-12-06, `grok-4.7`, tool-free read-only call |
| `xai-api` backend | implemented, **not verified live** (no API key used); the no-key failure path is tested |
| Soul8 executor adapter for the `grok` CLI | implemented in the main (private) executor; one real call through its command line succeeded, but it has not yet run inside the executor's assignment and review flow, so Grok is not yet marked "verified" for automatic team assignment |

## Roadmap

1. Verify the `xai-api` backend with a real API key.
2. Compare Grok's findings with same-vendor review on the same plans: does a different vendor catch more?
3. Let Soul8's head agent pick Grok as a reviewer automatically once the model passes the executor's live verification.
4. Add an optional web-search mode for fact-checking plans that cite external requirements.

## Earlier mock example

[`examples/output/`](examples/output/) holds the original **MOCK RUN**. It is a canned fixture, **not produced by Grok**, and every file in it says so. It shows the pipeline without credentials; the review there is illustrative, while the plan is a real draft from this project (requiring evidence for `PASS` verdicts).

| Mock finding | Severity | Decision |
|---|---|---|
| M1 Document-project path not covered | high | S1 accepted |
| A1 A non-empty `checked` list does not prove inspection | high | S4 accepted |
| M2 Whitespace-only / non-list values untested | medium | S2 accepted |
| A2 "Models will follow the format" is untested | medium | S4 accepted |
| M3 Old test fixtures not updated | low | S3 deferred |

## About Soul8

Soul8 Lite runs projects from planning to development to review on a single always-on machine, with a human deciding only what must be human. The full executor is not published here; this repository contains only the standalone Grok review demo.
