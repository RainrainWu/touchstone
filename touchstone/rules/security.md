# Security

## security/leaked-secret
A key, password or token appears in code, logs, tests or output.
- **Look at:** the diff, test fixtures, log statements and configuration.
- **Severity:** must-fix, always. Report where it is and that it needs rotating, never its value.
- **Except:** a value that is clearly fake and marked as such in a test.

## security/authorization-hole
Authorization has an obvious hole: a path without a check, a check on the wrong subject, or trust in
an identity the client supplies.
- **Look at:** every new or changed entry point, and the checks its siblings run.
- **Severity:** must-fix, always.
- **Except:** an entry point public by design, as the ticket or the code states.
