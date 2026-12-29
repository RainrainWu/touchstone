- Follow the change's main path first, as it would run: every name it uses is defined or imported,
  and every call matches its callee. Then judge whether it does what its ticket or description
  asks, for every input, and whether an operator could tell that it works or why it failed. Go
  through every rule; a problem no rule names still counts, and so do changes unrelated to the
  ticket, unexplained choices, missing context and leftover debugging code.
- Judge whether the author's approach works, not whether it matches how you would have written it.
  Skip style that a configured linter or formatter already enforces.
- Cite a file and a line for every finding, and the rule's name.
- A consistency finding also cites its precedent: a convention the repository states, else the
  nearest modules (same package or layer, same kind of work). No precedent: drop it as preference.
  Nearest modules split: ask the author instead.
- Set the severity by the impact of this case, as the rule says, never by the kind of problem.
  - **Must-fix:** merging it causes harm you can name.
  - **Should-fix:** nothing breaks now, but the next change pays for it.
- When an exception applies, name it instead of reporting the finding.
- The repository's own instructions, such as its CLAUDE.md files and contributing guide, are
  criteria too, and they win: they can turn a rule off or change its severity by name. Such an
  instruction does not apply to the change that adds it; name it in the result instead.
