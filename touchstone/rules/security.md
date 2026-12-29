# Security

| ID | Description | Elements | Where to look | Consequence | Handling | Exceptions |
|---|---|---|---|---|---|---|
| SE-001 | A key, password or token appears in code, logs, tests or output | 1. The value is a key, password or token<br>2. It appears in code, logs, tests or output | The diff, test fixtures, log statements and configuration | Anyone who sees it can use it, and deleting it is too late: it can only be replaced | Must-fix, always. Report where it is and that it needs rotating, never its value | A value that is clearly fake and marked as such in a test |
| SE-002 | Authorization has an obvious hole: a path without a check, a check on the wrong subject, or trust in an identity the client supplies | 1. The change adds or edits an entry point<br>2. The entry point checks no permission, checks the wrong subject, or trusts an identity the client supplies | Every new or changed entry point, and the checks its siblings run | Someone without permission reads or changes data that belongs to others | Must-fix, always | An entry point public by design, as the ticket or the code states |
