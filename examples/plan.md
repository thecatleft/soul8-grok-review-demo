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
