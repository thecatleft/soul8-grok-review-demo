# Independent review of the plan

> **MOCK RUN.** This review was NOT produced by Grok. It is a canned fixture used to show the pipeline without credentials.

Reviewer: `mock-fixture` via `mock`. Verdict: **NEEDS_REVISION**

## Missed requirements

- **M1** [high] Only the code-project review path is mentioned. Document projects use a separate reviewer prompt and parser call site; if they are not updated, a PASS without evidence is still accepted there.
- **M2** [medium] Whitespace-only or non-list `checked` values are not covered by the tests, so an empty-looking entry could pass the check.
- **M3** [low] Existing test fixtures that emit a bare PASS are not listed for update, so the suite may fail for reasons unrelated to the feature.

## Unsupported assumptions

- **A1** [high] A non-empty `checked` list does not prove the reviewer inspected anything; a model can write plausible but unverified entries.  
  Evidence needed: Run a real reviewer on a small task and compare the listed items with the files it could actually open.
- **A2** [medium] "Reviewer models will follow the new format reliably" is untested; repeated format errors could stall tasks.  
  Evidence needed: Count format-error retries over a few real runs.

## Suggested changes

- **S1** (addresses M1) Apply the same evidence rule to the document-project reviewer and parser, not only the code path.
- **S2** (addresses M2) Add tests for an empty list, a whitespace-only entry, and a non-list value.
- **S3** (addresses M3) Update existing PASS fixtures to include `checked` in the same change.
- **S4** (addresses A1, A2) State the limit explicitly (format check only, not proof of inspection) and verify with one real-model run before relying on it.
