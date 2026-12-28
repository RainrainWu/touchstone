# Service

Backend services, APIs and workers: authorization, validation, external clients, telemetry and
migrations.

## Security

### security/authorization-hole
Authorization has an obvious hole: a path without a check, a check on the wrong subject, or trust in
an identity the client supplies.
- **Look at:** every new or changed entry point, and the checks its siblings run.
- **Severity:** must-fix, always.
- **Except:** an entry point public by design, as the ticket or the code states.

## Interface

### interface/unvalidated-input
Data is not validated at the outermost boundary, as strictly as possible.
- **Look at:** handlers, consumers, readers of files and of external responses; injection into
  queries, shell, templates and prompts; allowlists rather than denylists.
- **Severity:** must-fix when unvalidated data reaches storage or another service; should-fix
  otherwise.
- **Except:** data from an internal source the repository already validates.

### interface/scattered-client
A call to an external system bypasses its single entry module.
- **Look at:** existing clients for that system; a timeout on every external call, because a missing
  one hangs silently.
- **Severity:** must-fix when it skips retries, timeouts, authentication or metrics; should-fix
  otherwise.
- **Except:** none.

### interface/leaked-model
An internal or third-party model is exposed across an external interface without wrapping.
- **Look at:** responses, messages and public signatures that return storage models or a vendor's
  types directly.
- **Severity:** must-fix when it exposes fields that should stay internal, or ties a public contract
  to a storage or vendor schema; should-fix otherwise.
- **Except:** none.

## Observability

### observability/missing-log
A hot spot on a functional path has no appropriate log.
- **Look at:** entry points, external calls, state changes and error paths; events with named fields
  rather than values written into the message.
- **Severity:** must-fix when a failure there would go unseen; should-fix otherwise.
- **Except:** a path already covered by tracing or metrics.

### observability/metric
A useful metric is not tracked, or is computed wrongly.
- **Look at:** the metrics siblings emit, and the alerts and dashboards that read them.
- **Severity:** must-fix when wrong; should-fix when missing.
- **Except:** none.

## Data

### data/unsafe-migration
A data migration is unsafe to deploy.
- **Look at:** whether it is reversible or safely forward-only, ordered with the code that needs it,
  tested on realistic data, and safe to run twice.
- **Severity:** must-fix when it would lose data or break the running version; should-fix when it is
  only easy to get wrong.
- **Except:** none.
