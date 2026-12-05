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

> **MOCK RUN.** This review was NOT produced by Grok. It is a canned fixture used to show the pipeline without credentials.

Outcome: **REVISED_HIGH_RISK_FINDINGS**

- [x] **S1** (accepted, addresses a high finding): Apply the same evidence rule to the document-project reviewer and parser, not only the code path.
- [x] **S2** (accepted, addresses a medium finding): Add tests for an empty list, a whitespace-only entry, and a non-list value.
- [ ] **S3** (deferred, addresses a low finding): Update existing PASS fixtures to include `checked` in the same change.
- [x] **S4** (accepted, addresses a high finding): State the limit explicitly (format check only, not proof of inspection) and verify with one real-model run before relying on it.

Accepted changes still have to be written into the plan body by its author; this file records the decision, it does not rewrite the plan.
