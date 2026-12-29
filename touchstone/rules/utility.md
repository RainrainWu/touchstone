# Utility

## utility/missing-log
A hot spot on a functional path has no appropriate log.
- **Look at:** entry points, external calls, state changes and error paths; events with named fields
  rather than values written into the message.
- **Severity:** must-fix when a failure there would go unseen; should-fix otherwise.
- **Except:** a path already covered by tracing or metrics.

## utility/bad-metric
A useful metric is not tracked, or is computed wrongly.
- **Look at:** the metrics siblings emit, and the alerts and dashboards that read them.
- **Severity:** must-fix when wrong; should-fix when missing.
- **Except:** none.

## utility/miswired-deployment
A deployment flow is wired incorrectly, or is counterintuitive and easy to get wrong.
- **Look at:** deployment and workflow definitions, and their counterparts in other environments;
  data migrations: reversible or safely forward-only, ordered with the code that needs them, tested
  on realistic data, and safe to run twice.
- **Severity:** must-fix when it would deploy wrongly; should-fix when it is only easy to get wrong.
- **Except:** none.
