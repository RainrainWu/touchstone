# Verification

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| VE-001 | A piece of logic or a branch has no test | New branches against the tests in the diff | Must-fix for new behavior and fixes; should-fix otherwise | Code with no logic, such as wiring and declarations; a branch whose breakage an existing test already catches |
| VE-002 | A test resource is built again instead of reused | Fixtures, factories and helpers in the test tree | Should-fix: make the shared one flexible enough instead of building another |  |
| VE-003 | A test has little return, such as a true-negative path, because it catches nothing another does not | What each new test can catch that no other does | Should-fix: remove it | A negative path that guards a past bug |
