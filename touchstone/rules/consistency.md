# Consistency

## consistency/duplicate-package
An extra package does what an installed one already does.
- **Look at:** the manifest and lockfile diff; installed packages with the same purpose.
- **Severity:** must-fix when the two treat the same data differently, or the new one enters a
  public interface; should-fix otherwise.
- **Except:** the installed one lacks a needed capability, or the change says it is being replaced.

## consistency/style-break
The change breaks the design style of the codebase or of its neighbors.
- **Look at:** modules in the same package or layer, and modules doing the same kind of work,
  including the libraries they use for it.
- **Severity:** must-fix when it crosses a serialization boundary or reaches stored data;
  should-fix otherwise.
- **Except:** the nearest modules are split, which is a question to the author; the change follows a
  convention the repository states.

## consistency/misplaced-code
Code sits outside the module or class that owns its concern.
- **Look at:** where similar code lives; the imports of neighboring modules; the direction of
  dependencies between layers; reaches into another component's storage or internals; whether the
  code-owners file routes new paths to the right reviewers.
- **Severity:** must-fix when it creates an import cycle or inverts the layers; should-fix
  otherwise.
- **Except:** a temporary placement with a recorded follow-up.
