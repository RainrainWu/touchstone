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

## utility/unpinned-source
A module source or an action is not pinned to a reference that exists.
- **Look at:** every module source, action, base image and provider the diff adds or changes; the
  reference itself, at its source.
- **Severity:** must-fix when the reference does not exist, or a third party can move it;
  should-fix otherwise.
- **Except:** a source in the same repository.

## utility/unknown-input
An input is not one the source accepts at the pinned reference.
- **Look at:** the source's declared inputs at that exact reference, never memory: names, types,
  required inputs and defaults.
- **Severity:** must-fix when it fails or is silently ignored; should-fix when it only repeats the
  default.
- **Except:** none.

## utility/environment-drift
A change to one environment does not come with the same change to its counterparts.
- **Look at:** the same file or block in each other environment.
- **Severity:** must-fix when production would run something no other environment has tried;
  should-fix otherwise.
- **Except:** the change says why the environments differ, or rolls out in stages.

## utility/miswired-deployment
A deployment flow is wired incorrectly, or is counterintuitive and easy to get wrong.
- **Look at:** deployment and workflow definitions: triggers, conditions, order, permissions, and
  which environment and version each step acts on; data migrations: reversible or safely
  forward-only, ordered with the code that needs them, tested on realistic data, and safe to run
  twice.
- **Severity:** must-fix when it would deploy wrongly; should-fix when it is only easy to get wrong.
- **Except:** none.
