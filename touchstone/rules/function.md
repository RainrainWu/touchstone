# Function

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| FU-001 | A requirement is not fully implemented | The ticket or plan against the diff | Must-fix | Scope the ticket or plan explicitly defers |
| FU-002 | Not every case is covered, error branches included | Empty, missing, duplicate, very large and malformed inputs; deleted or inactive records; time zones and date boundaries; assumed keys and formats; races on shared state, idempotent retries, ordering, locks and transactions; the failure path of every call | Must-fix when an uncovered case corrupts data or fails silently; should-fix when it fails loudly | A case the callers provably cannot produce |
| FU-003 | Similar or shared logic is not extracted | A search for the repeated logic; helpers in neighboring modules | Must-fix when the copies already differ; should-fix otherwise | Code that is alike by coincidence and will diverge |
| FU-004 | The change has an unintended negative effect on existing behavior | Callers of the changed code; public interfaces, stored data, message formats, configuration and environment variables (which arrive as strings); old and new versions running side by side | Must-fix | A behavior change the ticket asks for, with its callers updated |
| FU-005 | The change's own errors are not raised correctly, or carry no information | Raise sites and error paths: failures classified (transient or permanent, the caller's or ours) and handled where someone can act on them, the original cause kept, and no catch so broad that it hides real errors | Must-fix when a failure is swallowed or misreported; should-fix when only the message lacks context | Errors the repository deliberately converts at one boundary |
