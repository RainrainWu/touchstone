# Consistency

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| C1 | An extra package does what an installed one already does | The manifest and lockfile diff; installed packages with the same purpose | Must-fix when the two treat the same data differently, or the new one enters a public interface; should-fix otherwise | The installed one lacks a needed capability, or the change says it is being replaced |
| C2 | The change breaks the design style of the codebase or of its neighbors | Modules in the same package or layer, and modules doing the same kind of work, including the libraries they use for it | Must-fix when it crosses a serialization boundary or reaches stored data; should-fix otherwise | The nearest modules are split, which is a question to the author; the change follows a convention the repository states |
| C3 | Code sits outside the module or class that owns its concern | Where similar code lives; the imports of neighboring modules; the direction of dependencies between layers; reaches into another component's storage or internals; whether the code-owners file routes new paths to the right reviewers | Must-fix when it creates an import cycle or inverts the layers; should-fix otherwise | A temporary placement with a recorded follow-up |
