# Independent review of the plan

> Live run. Produced by `grok-4.7` via `grok-cli`.

Reviewer: `grok-4.7` via `grok-cli`. Verdict: **NEEDS_REVISION**

## Missed requirements

- **M1** [high] The goal requires a PASS to show what was actually inspected. The plan only rejects an empty checked list and never requires entries to match the files or plan items under review, or to carry evidence taken from them.
- **M2** [high] Retry of a malformed PASS has no attempt cap, no requirement to return the format error to the model, and no terminal outcome when checked stays empty.
- **M3** [medium] checked has no schema. Omitted field, null, non-array, blank strings, and duplicates are not defined, while the only PASS test is described as "without checked".
- **M4** [medium] Verdicts other than PASS and FIX are unspecified. The plan only exempts FIX from the checked requirement.
- **M5** [medium] Event-log recording has no event shape, no rule for non-PASS verdicts, and no compatibility requirement for current log readers.
- **M6** [medium] Tests omit the accept path (PASS with a valid checked list) and omit an assertion that checked is stored in the event log. Done-when only names the reject case, the FIX exemption, and existing tests.
- **M7** [medium] The stated failure, a PASS returned within seconds, is not in the acceptance criteria. Nothing constrains how fast a PASS with a non-empty list may be emitted.

## Unsupported assumptions

- **A1** [high] A non-empty checked list means those items were really inspected.  
  Evidence needed: A match of each entry to the review input, or a trace that those files or plan items were opened before the verdict.
- **A2** [high] Reviewer models will follow the new format reliably enough that retry is a sufficient backstop.  
  Evidence needed: Format-compliance rate on current reviewer PASS outputs, and the result after repeated malformed replies.
- **A3** [medium] Existing tests and downstream parsers still pass once PASS requires checked and the event log gains that field.  
  Evidence needed: Inventory of PASS fixtures and event-log consumers, including which fixtures omit checked today.
- **A4** [medium] FIX is the only verdict that should stay valid without checked.  
  Evidence needed: The full reviewer verdict set and which verdicts are approval-like.
- **A5** [low] Every review has files or plan items that can populate checked.  
  Evidence needed: Review input types that are not a file list or a plan, and what checked must contain for those inputs.

## Suggested changes

- **S1** (addresses M1, A1, A5) Define a valid checked entry as a reference to an artifact in the review input, and reject PASS when any entry is blank, duplicate-only, or outside that input.
- **S2** (addresses M2, A2) Cap retries, pass the validation error into the retry prompt, and set a non-PASS terminal result when checked is still empty.
- **S3** (addresses M3, M4, A4) Write the checked schema and the rule for every verdict, with non-empty checked required for PASS only.
- **S4** (addresses M5, M6, A3) Specify the event-log record, add tests for a valid PASS and for the log write, and update or exempt existing PASS fixtures and log readers.
- **S5** (addresses M7) Add an acceptance check for the seconds-scale PASS failure, or narrow the goal so timing is out of scope.
