# Verification

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| V1 | A piece of logic or a branch has no test | New branches against the tests in the diff | Must-fix for new behavior and fixes; should-fix for trivial paths | Code with no logic, such as wiring and declarations |
| V2 | A test resource is built again instead of reused | Fixtures, factories and helpers in the test tree | Should-fix: make the shared one flexible enough instead of building another |  |
| V3 | A test has little return, such as a true-negative path, because it catches nothing another does not | What each new test can catch that no other does | Should-fix: remove it | A negative path that guards a past bug |
