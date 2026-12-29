# Function

## function/missing-requirement
A requirement is not fully implemented.
- **Look at:** the ticket or plan against the diff.
- **Severity:** must-fix.
- **Except:** scope the ticket or plan explicitly defers.

## function/uncovered-case
Not every case is covered, error branches included.
- **Look at:** empty, missing, duplicate, very large and malformed inputs; deleted or inactive
  records; time zones and date boundaries; assumed keys and formats; races on shared state,
  idempotent retries, ordering, locks and transactions; the failure path of every call.
- **Severity:** must-fix when an uncovered case corrupts data or fails silently; should-fix when it
  fails loudly.
- **Except:** a case the callers provably cannot produce.

## function/duplicated-logic
Similar or shared logic is not extracted.
- **Look at:** a search for the repeated logic; helpers in neighboring modules.
- **Severity:** must-fix when the copies already differ; should-fix otherwise.
- **Except:** code that is alike by coincidence and will diverge.

## function/regression
The change has an unintended negative effect on existing behavior.
- **Look at:** callers of the changed code; public interfaces, stored data, message formats,
  configuration and environment variables (which arrive as strings); old and new versions running
  side by side.
- **Severity:** must-fix.
- **Except:** a behavior change the ticket asks for, with its callers updated.

## function/mishandled-error
The change's own errors are not raised correctly, or carry no information.
- **Look at:** raise sites and error paths: failures classified (transient or permanent, the
  caller's or ours) and handled where someone can act on them, the original cause kept, and no
  catch so broad that it hides real errors.
- **Severity:** must-fix when a failure is swallowed or misreported; should-fix when only the
  message lacks context.
- **Except:** errors the repository deliberately converts at one boundary.
