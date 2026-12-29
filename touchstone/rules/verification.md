# Verification

| ID | Description | Where to look | Consequence | Handling | Exceptions |
|---|---|---|---|---|---|
| VE-001 | No test fails when a piece of logic or a branch breaks | New branches against the tests in the diff; tests that check a call was made, not what came of it | A later change breaks it, and nobody notices before it goes live | Must-fix for new behavior and fixes; should-fix otherwise | Code with no logic, such as wiring and declarations |
| VE-002 | A test resource is built again instead of reused | Fixtures, factories and helpers in the test tree | One change of format means editing several copies, and tests grow more and more unlike each other | Should-fix: make the shared one flexible enough instead of building another |  |
| VE-003 | A test has little return, such as a true-negative path, because it catches nothing another does not | What each new test can catch that no other does | Tests get slower and take more upkeep, without protecting anything more | Should-fix: remove it | A negative path that guards a past bug |
