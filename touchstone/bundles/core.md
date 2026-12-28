# Core

Any code repository: consistency, leaked secrets, function, practice, tests and wrong calls.

## Consistency

### consistency/duplicate-package
An extra package does what an installed one already does.
- **Look at:** the manifest and lockfile diff; installed packages with the same purpose.
- **Severity:** must-fix when the two treat the same data differently, or the new one enters a
  public interface; should-fix otherwise.
- **Except:** the installed one lacks a needed capability, or the change says it is being replaced.
- **Report:** adds a second date library, and the two parse `01/02/2026` differently.
- **Skip:** adds an async client because the installed one is synchronous only.

### consistency/design-style
The change breaks the design style of the codebase or of its neighbors.
- **Look at:** modules in the same package or layer, and modules doing the same kind of work,
  including the libraries they use for it.
- **Severity:** must-fix when it crosses a serialization boundary or reaches stored data;
  should-fix otherwise.
- **Except:** the change follows a convention the repository states.
- **Report:** every sibling event uses `snake_case` keys; this one is stored with `camelCase`.
- **Skip:** you would have used a class where the author, like half the package, used functions.

### consistency/misplaced-code
Code sits outside the module or class that owns its concern.
- **Look at:** where similar code lives; the imports of neighboring modules; the direction of
  dependencies between layers; reaches into another component's storage or internals; whether the
  code-owners file routes new paths to the right reviewers.
- **Severity:** must-fix when it creates an import cycle or inverts the layers; should-fix
  otherwise.
- **Except:** a temporary placement with a recorded follow-up.
- **Report:** a domain model imports the HTTP handler to reuse its formatting helper.
- **Skip:** a helper used once, kept next to its only caller.

## Security

### security/leaked-secret
A key, password or token appears in code, logs, tests or output.
- **Look at:** the diff, test fixtures, log statements and configuration.
- **Severity:** must-fix, always. Report where it is and that it needs rotating, never its value.
- **Except:** a value that is clearly fake and marked as such in a test.
- **Report:** an error handler logs the full request headers, `Authorization` included.
- **Skip:** `api_key="test-not-a-real-key"` in a fixture.

## Function

### function/missing-requirement
A requirement is not fully implemented.
- **Look at:** the ticket or plan against the diff.
- **Severity:** must-fix.
- **Except:** scope the ticket or plan explicitly defers.
- **Report:** the ticket asks for export in two formats; the second returns an empty file.
- **Skip:** the second format is listed under "next step" in the ticket.

### function/uncovered-case
Not every case is covered, error branches included.
- **Look at:** empty, missing, duplicate, very large and malformed inputs; deleted or inactive
  records; time zones and date boundaries; assumed keys and formats; races on shared state,
  idempotent retries, ordering, locks and transactions; the failure path of every call.
- **Severity:** must-fix when an uncovered case corrupts data or fails silently; should-fix when it
  fails loudly.
- **Except:** a case the callers provably cannot produce.
- **Report:** a retry after a timeout inserts the same payment twice.
- **Skip:** no check for an empty list that the only caller has already rejected.

### function/duplicated-logic
Similar or shared logic is not extracted.
- **Look at:** a search for the repeated logic; helpers in neighboring modules.
- **Severity:** must-fix when the copies already differ; should-fix otherwise.
- **Except:** code that is alike by coincidence and will diverge.
- **Report:** a third copy of the discount calculation, which rounds differently from the others.
- **Skip:** two validators that both check a length, for unrelated fields.

### function/regression
The change has an unintended negative effect on existing behavior.
- **Look at:** callers of the changed code; public interfaces, stored data, message formats,
  configuration and environment variables (which arrive as strings); old and new versions running
  side by side.
- **Severity:** must-fix.
- **Except:** a behavior change the ticket asks for, with its callers updated.
- **Report:** a function now returns `None` instead of raising, and two callers use the result
  unchecked.
- **Skip:** a renamed function whose callers all change in the same diff.

### function/error-handling
The change's own errors are not raised correctly, or carry no information.
- **Look at:** raise sites and error paths: failures classified (transient or permanent, the
  caller's or ours) and handled where someone can act on them, the original cause kept, and no
  catch so broad that it hides real errors.
- **Severity:** must-fix when a failure is swallowed or misreported; should-fix when only the
  message lacks context.
- **Except:** errors the repository deliberately converts at one boundary.
- **Report:** `except Exception: return []` makes an outage look like "no results".
- **Skip:** the API layer maps every domain error to a status code in one place.

## Practice

### practice/language-idiom
The change departs from the language's best practices.
- **Look at:** the language's idioms and the linter's configuration; query counts, unbounded loops
  or loads, and missing pagination on hot paths.
- **Severity:** must-fix when it causes a correctness or resource bug; should-fix otherwise.
- **Except:** a deliberate departure the code explains.
- **Report:** one query per row inside a loop over every customer.
- **Skip:** anything a configured linter or formatter already reports.

### practice/rigid-structure
The structure leaves no room for the development that follows.
- **Look at:** extensions reasonably foreseeable from the domain, even with no ticket or TODO naming
  them; how siblings allow extension; modules, classes and functions that do more than one thing or
  mix levels of abstraction.
- **Severity:** should-fix, only when you can name a concrete extension and what leaving no room
  costs later, such as a public interface change or a data migration; otherwise do not report it.
- **Except:** none.
- **Report:** a single `currency` column on an invoice, in a product that already sells in two.
- **Skip:** "this might need to be configurable one day".

### practice/misleading-name
A name misleads, or a trick works only by accident.
- **Look at:** names against what the code does, in the domain's words and without abbreviations;
  one concept named differently across the code; shortcuts that rely on side effects.
- **Severity:** must-fix when the name hides a side effect or the wrong unit; should-fix otherwise.
- **Except:** none.
- **Report:** `get_user()` creates the user when none exists.
- **Skip:** a clear name you would have worded differently.

### practice/loose-type
A value or object is not defined with the most fitting and strict type available.
- **Look at:** free-form strings, numbers and dictionaries standing for a closed set, a unit, an
  identifier or a record; boolean flags, callables passed around and loose option dictionaries; a
  constraint checked at each call site instead of in the model; a variant without its own type and
  required fields.
- **Severity:** must-fix when the loose type lets an invalid value reach storage or another service;
  should-fix otherwise.
- **Except:** none.
- **Report:** `status: str` is stored as received, though only three values are valid.
- **Skip:** free text that really is free text, such as a comment body.

### practice/type-annotation
A type annotation is missing or wrong.
- **Look at:** signatures and public interfaces in the diff, and untyped functions the change edits.
- **Severity:** must-fix when wrong; should-fix when missing.
- **Except:** a wholly untyped file, which is a separate ticket.
- **Report:** annotated `-> User`, but it returns `None` when the user is missing.
- **Skip:** a language or repository that uses no annotations.

## Verification

### verification/untested-logic
A piece of logic or a branch has no test.
- **Look at:** new branches against the tests in the diff.
- **Severity:** must-fix for new behavior and fixes; should-fix for trivial paths.
- **Except:** code with no logic, such as wiring and declarations.
- **Report:** a bug fix without a test that fails when the fix is removed.
- **Skip:** a new constant.

### verification/duplicate-fixture
A test resource is built again instead of reused.
- **Look at:** fixtures, factories and helpers in the test tree.
- **Severity:** should-fix: make the shared one flexible enough instead of building another.
- **Except:** none.
- **Report:** a new `make_order()` next to a shared order factory that lacks one field.
- **Skip:** two literal values written inline in one short test.

### verification/redundant-test
A test has little return, such as a true-negative path, because it catches nothing another does not.
- **Look at:** what each new test can catch that no other does.
- **Severity:** should-fix: remove it.
- **Except:** a negative path that guards a past bug.
- **Report:** five tests of the same branch with different names in the input.
- **Skip:** a test for a boundary value, next to one for a typical value.

## Interface

### interface/wrong-call
A call is wrong, or uses something about to be deprecated.
- **Look at:** the callee's source at the version the repository pins, never memory; signatures and
  payload shapes that do not exist there; deprecation notices.
- **Severity:** must-fix when wrong; should-fix when about to be deprecated.
- **Except:** a deprecated call with no replacement yet.
- **Report:** passes `timeout_ms`, but the pinned version takes `timeout`, in seconds.
- **Skip:** the call is wrong for the latest version, but right for the pinned one.
