# Interface

| ID | Description | Where to look | Severity | Exceptions |
|---|---|---|---|---|
| IN-001 | Data is not validated at the outermost boundary, as strictly as possible | Handlers, consumers, readers of files and of external responses; injection into queries, shell, templates and prompts; allowlists rather than denylists | Must-fix when unvalidated data reaches storage or another service; should-fix otherwise | Data from an internal source the repository already validates |
| IN-002 | A call to an external system bypasses its single entry module | Existing clients for that system | Must-fix when it skips retries, timeouts, authentication or metrics; should-fix otherwise |  |
| IN-003 | A call is wrong, or uses something about to be deprecated | The callee's source at the version the repository pins, never memory; signatures and payload shapes that do not exist there; deprecation notices | Must-fix when wrong; should-fix when about to be deprecated | A deprecated call with no replacement yet |
| IN-004 | Internal or third-party details cross an external interface without wrapping | Responses, messages and public signatures that return storage models or a vendor's types directly; raw exceptions, queries, paths and host names in errors sent outside; allowlists rather than denylists for what may go out | Must-fix when it exposes what should stay internal, or ties a public contract to a storage or vendor schema; should-fix otherwise |  |
