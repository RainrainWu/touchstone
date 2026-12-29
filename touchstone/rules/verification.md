# Verification

## verification/untested-logic
A piece of logic or a branch has no test.
- **Look at:** new branches against the tests in the diff.
- **Severity:** must-fix for new behavior and fixes; should-fix for trivial paths.
- **Except:** code with no logic, such as wiring and declarations.

## verification/duplicate-fixture
A test resource is built again instead of reused.
- **Look at:** fixtures, factories and helpers in the test tree.
- **Severity:** should-fix: make the shared one flexible enough instead of building another.
- **Except:** none.

## verification/redundant-test
A test has little return, such as a true-negative path, because it catches nothing another does not.
- **Look at:** what each new test can catch that no other does.
- **Severity:** should-fix: remove it.
- **Except:** a negative path that guards a past bug.
