# Interface

## interface/wrong-call
A call is wrong, or uses something about to be deprecated.
- **Look at:** the callee's source at the version the repository pins, never memory; signatures and
  payload shapes that do not exist there; deprecation notices.
- **Severity:** must-fix when wrong; should-fix when about to be deprecated.
- **Except:** a deprecated call with no replacement yet.

## interface/unvalidated-input
Data is not validated at the outermost boundary, as strictly as possible.
- **Look at:** handlers, consumers, readers of files and of external responses; injection into
  queries, shell, templates and prompts; allowlists rather than denylists.
- **Severity:** must-fix when unvalidated data reaches storage or another service; should-fix
  otherwise.
- **Except:** data from an internal source the repository already validates.

## interface/scattered-client
A call to an external system bypasses its single entry module.
- **Look at:** existing clients for that system; a timeout on every external call, because a missing
  one hangs silently.
- **Severity:** must-fix when it skips retries, timeouts, authentication or metrics; should-fix
  otherwise.
- **Except:** none.

## interface/leaked-model
An internal or third-party model is exposed across an external interface without wrapping.
- **Look at:** responses, messages and public signatures that return storage models or a vendor's
  types directly.
- **Severity:** must-fix when it exposes fields that should stay internal, or ties a public contract
  to a storage or vendor schema; should-fix otherwise.
- **Except:** none.
