# Utility

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| UT-001 | A functional path does not log enough to tell what happened when it fails | Entry points, external calls, state changes and error paths | Must-fix when a failure leaves no trace; should-fix when the trace does not tell why | A path already covered by tracing or metrics |
| UT-002 | The change lacks a metric its siblings emit, or computes one wrongly | The metrics siblings emit, and the alerts and dashboards that read them | Must-fix when wrong; should-fix when missing |  |
| UT-003 | A deployment flow is wired incorrectly, or lets an ordinary slip deploy wrongly | Deployment and workflow definitions, and their counterparts in other environments; data migrations: reversible or safely forward-only, ordered with the code that needs them, tested on realistic data, and safe to run twice | Must-fix when it deploys wrongly as written; should-fix when it takes a slip |  |
| UT-004 | A module source or an action is not pinned to a reference that exists | Every module source, action, base image and provider the diff adds or changes; the reference itself, at its source | Must-fix when the reference does not exist, or a third party can move it; should-fix otherwise | A source in the same repository |
| UT-005 | An input is not one the source accepts at the pinned reference | The source's declared inputs at that exact reference, never memory: names, types, required inputs and defaults | Must-fix when it fails or is silently ignored; should-fix when it only repeats the default |  |
| UT-006 | A change to one environment does not come with the same change to its counterparts | The same file or block in each other environment | Must-fix when production would run something no other environment has tried; should-fix otherwise | The change says why the environments differ, or rolls out in stages |
| UT-007 | The change does not say what must be ready before it goes live | Secrets, permissions, settings, tables and columns, infrastructure and other pull requests the change newly relies on | Must-check | The same change or the deployment flow creates it first |
