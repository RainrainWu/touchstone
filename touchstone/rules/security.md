# Security

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| SE-001 | A key, password or token appears in code, logs, tests or output | The diff, test fixtures, log statements and configuration | Must-fix, always. Report where it is and that it needs rotating, never its value | A value that is clearly fake and marked as such in a test |
| SE-002 | Authorization has an obvious hole: a path without a check, a check on the wrong subject, or trust in an identity the client supplies | Every new or changed entry point, and the checks its siblings run | Must-fix, always | An entry point public by design, as the ticket or the code states |
