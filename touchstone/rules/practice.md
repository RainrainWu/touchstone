# Practice

## practice/unidiomatic-code
The change departs from the language's best practices.
- **Look at:** the language's idioms and the linter's configuration; query counts, unbounded loops
  or loads, and missing pagination on hot paths.
- **Severity:** must-fix when it causes a correctness or resource bug; should-fix otherwise.
- **Except:** a deliberate departure the code explains.

## practice/rigid-structure
The structure leaves no room for the development that follows.
- **Look at:** extensions reasonably foreseeable from the domain, even with no ticket or TODO naming
  them; how siblings allow extension; modules, classes and functions that do more than one thing or
  mix levels of abstraction.
- **Severity:** should-fix, only when you can name a concrete extension and what leaving no room
  costs later, such as a public interface change or a data migration; otherwise do not report it.
- **Except:** none.

## practice/misleading-name
A name misleads, or a trick works only by accident.
- **Look at:** names against what the code does, in the domain's words and without abbreviations;
  one concept named differently across the code; shortcuts that rely on side effects.
- **Severity:** must-fix when the name hides a side effect or the wrong unit; should-fix otherwise.
- **Except:** none.

## practice/loose-type
A value or object is not defined with the most fitting and strict type available.
- **Look at:** free-form strings, numbers and dictionaries standing for a closed set, a unit, an
  identifier or a record; boolean flags, callables passed around and loose option dictionaries; a
  constraint checked at each call site instead of in the model; a variant without its own type and
  required fields.
- **Severity:** must-fix when the loose type lets an invalid value reach storage or another service;
  should-fix otherwise.
- **Except:** none.

## practice/bad-annotation
A type annotation is missing or wrong.
- **Look at:** signatures and public interfaces in the diff, and untyped functions the change edits.
- **Severity:** must-fix when wrong; should-fix when missing.
- **Except:** a wholly untyped file, which is a separate ticket.
