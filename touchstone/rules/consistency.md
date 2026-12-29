# Consistency

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| CO-001 | An extra package does what an installed one already does | The manifest and lockfile diff; installed packages with the same purpose | Must-fix when the two treat the same data differently, or the new one enters a public interface; should-fix otherwise | The installed one lacks a needed capability, or the change says it is being replaced |
| CO-002 | The change breaks the design style of the codebase or of its neighbors | Modules in the same package or layer, and modules doing the same kind of work, including the libraries they use for it; one concept named differently across the code | Must-fix when it crosses a serialization boundary or reaches stored data; should-fix otherwise | The nearest modules are split, which is a question to the author; the change follows a convention the repository states |
| CO-003 | Code sits outside the module or class that owns its concern | Where similar code lives; the imports of neighboring modules; the direction of dependencies between layers; reaches into another component's storage or internals | Must-fix when it creates an import cycle or inverts the layers; should-fix otherwise | A temporary placement with a recorded follow-up |
| CO-005 | Similar or shared logic is not extracted | A search for the repeated logic; helpers in neighboring modules | Must-fix when the copies already differ; should-fix otherwise | Code that is alike by coincidence and will diverge |
