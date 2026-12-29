# AGENTS.md

touchstone holds review criteria, a command that exports them and a GitHub Action that reviews with
them. It is public: never write a company's code, names or systems here.

| Part | Where |
|---|---|
| Rules, one file per category | `touchstone/rules/` |
| Which rules each bundle picks | `touchstone/bundles.json` |
| The action's own instructions to Claude, how to judge included | `touchstone/review.md` |
| Reading, selecting and rendering rules, without side effects | `touchstone/catalog.py` |
| The action's prompt and tool permissions | `touchstone/action.py` |
| Command line | `touchstone/cli.py` |
| Action | `action.yml`, wrapping `anthropics/claude-code-action` |

## Rules

- A category is a table, and a rule is a row: ID, description, elements, where to
  look, consequence, handling and exceptions, left empty when there are none. It holds no examples.
- The description names the violation. The elements are what makes it one: a numbered list, all of
  which a change must meet, in terms a reviewer can check against the code and never a feeling, such
  as useful or easy to get wrong. When to report belongs there; where to look only helps to find it.
  An element repeats no exception, and each case that handling tells apart meets every element.
- The consequence says what happens when the violation stays, in any project, and never how bad it
  is.
- Handling is Must-fix, Should-fix or Must-check, which asks the author to confirm what the change
  alone cannot show. Its conditions are facts in the code. How much a violation matters in one
  project, how far it reaches and how strict to be belong to whoever imports the rules.
- A rule stands alone, because a selection can take it without the others: it never refers to
  another rule or relies on what its category shares. A change can break several rules at once.
- An ID is the category's two letters and the number after its highest, as in `FU-004`. The letters
  are the first two of the category. An ID stays: other repositories refer to it, so never renumber
  or reuse one, such as `CO-004` and `FU-003`. Removing a rule is a major release.
- Consistency compares a change with what is around it; Rigor looks at the implementation itself,
  its correctness included. A wrong comment or document is Rigor; badly split modules are
  Consistency.
- A category says what kind of violation a rule is; a bundle says what kind of repository needs it.
  A bundle picks rules from any category. Every rule is in at least one, and no bundle repeats
  `baseline`. Add a bundle only when its repositories need a set of rules no other bundle gives.
- A selection has the same two fields everywhere, `include` and `exclude`: in the action, on the
  command line and in `catalog.Selection`. Each takes bundles and IDs, never a category, so no
  bundle takes a category's name.
- An export holds violations only. How to judge with them belongs to the reader who imports them;
  for the action, that is `review.md`.
- The package has no dependencies, because the action runs it with the runner's `python3`.
- The action's inputs reach the script as `TOUCHSTONE_*` variables, never inside it. Claude may only
  read and comment on the one pull request; keep `dontAsk`, since the wrapped action's default mode
  can approve other tools.
- No function starts with an underscore, and a docstring is one line.

## Commands

```bash
uv sync
uv run pytest
uv run ruff check && uv run ruff format --check && uv run ty check
```

The label `self-test` on a pull request runs the action from that branch.

## Releases

Set the version with `uv version X.Y.Z` in a pull request. On its merge commit, push the tag
`vX.Y.Z` and move the major tag `vX`, which `uses: RainrainWu/touchstone@vX` follows.
