# Plan: require evidence for PASS verdicts in the reviewer step

Author: builder agent (draft v1)

## Goal
Reviewers in Soul8 sometimes return `PASS` within seconds without showing what they looked at.
Make a `PASS` verdict trustworthy by requiring the reviewer to list what it actually checked.

## Approach
1. Extend the reviewer output format with a `checked` list: files or plan items the reviewer inspected.
2. When the verdict is `PASS` and `checked` is empty, treat the output as malformed and retry.
3. Update the reviewer prompts so they ask for `checked`.
4. Record `checked` in the event log next to the verdict.

## Assumptions
- Reviewer models will follow the new format reliably.
- A non-empty `checked` list means the reviewer really inspected those items.

## Tests
- A `PASS` without `checked` is rejected.
- A `FIX` without `checked` is still accepted.

## Done when
- All existing tests pass and the two new tests pass.

---

## Revisions from independent review

> Live run. Produced by `grok-4.7` via `grok-cli`.

Outcome: **REVISED_HIGH_RISK_FINDINGS**

- [x] **S1** (accepted, addresses a high finding): Define a valid checked entry as a reference to an artifact in the review input, and reject PASS when any entry is blank, duplicate-only, or outside that input.
- [x] **S2** (accepted, addresses a high finding): Cap retries, pass the validation error into the retry prompt, and set a non-PASS terminal result when checked is still empty.
- [x] **S3** (accepted, addresses a medium finding): Write the checked schema and the rule for every verdict, with non-empty checked required for PASS only.
- [x] **S4** (accepted, addresses a medium finding): Specify the event-log record, add tests for a valid PASS and for the log write, and update or exempt existing PASS fixtures and log readers.
- [x] **S5** (accepted, addresses a medium finding): Add an acceptance check for the seconds-scale PASS failure, or narrow the goal so timing is out of scope.

Accepted changes still have to be written into the plan body by its author; this file records the decision, it does not rewrite the plan.
