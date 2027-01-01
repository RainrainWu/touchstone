# AGENTS.md

touchstone holds review criteria, a command that exports them and a GitHub Action that reviews with
them. It is public: never write a company's code, names or systems here.

| Part | Where |
|---|---|
| Rules, one file per category | `touchstone/rules/` |
| How to judge with the rules; part of every export | `touchstone/method__judging.md` |
| When a violation does its harm, graded; part of every export | `touchstone/criteria__occurrence.md` |
| Which rules each bundle picks | `touchstone/bundles.json` |
| The action's own instructions to Claude | `touchstone/review.md` |
| The form of a review's findings | `touchstone/findings.schema.json` |
| Reading, selecting and rendering rules, without side effects | `touchstone/catalog.py` |
| The action's prompt and tool permissions | `touchstone/action.py` |
| Command line | `touchstone/cli.py` |
| Action | `action.yml`, wrapping `anthropics/claude-code-action` |

## Writing a rule

A category is a table, and a rule is a row, with no examples:

| Column | Holds |
|---|---|
| ID | The category's first two letters and the number after its highest, as in `FU-004` |
| Description | The violation, named |
| Elements | A numbered list of what makes it one, all of which a change must meet. A reviewer can check each against the code; none is a feeling, such as useful or easy to get wrong |
| Signals | A bulleted list of what a reader sees in the change that makes it suspicious: concrete enough to recognize, such as a branch no test reaches, never only a place to look, a feeling or a comparison, which is for the elements. Add one only for a real miss. A signal starts a candidate and proves nothing |
| Consequence | What happens in any project when it stays, never how bad that is |
| Handling | Check, Raise or Fix, as `method__judging.md` defines them; several are a numbered list, the lowest priority first, and the last whose condition holds counts. Conditions are facts in the code, or the occurrence, named by its grade. Raise only where leaving it has a gain to weigh against its cost: a small reach alone never lowers a Fix. Clarify is the reviewer's, never a rule's |
| Exceptions | When it is fine; empty when there are none |

- What can go wrong needs a cause a reviewer can name in the code, a caller or a dependency's
  documentation. Never write a rule for a what-if that fits any code, such as a process killed
  midway.
- An element repeats no exception, and each case that handling tells apart meets every element.
- A rule holds no instruction on how to review: how to judge goes in `method__judging.md`, and what
  the action's reviewer must never do in the invariants of `review.md`.
- A rule stands alone, because a selection can take it without the others: it never refers to
  another rule or relies on what its category shares. A change can break several rules at once.
- An ID stays, because other repositories refer to it: never renumber or reuse one, such as `CO-004`
  and `FU-003`. Removing a rule is a major release.
- An export holds the violations, how to judge with them and the grades of occurrence. How much a
  violation matters in one project, how far it reaches and how strict to be belong to whoever
  imports it, and so does the last word on each candidate.

## Grouping rules

- **Category:** what kind of violation a rule is. Consistency compares a change with what is around
  it, badly split modules included; Rigor looks at the implementation itself, its correctness and a
  wrong comment or document included.
- **Bundle:** what kind of repository needs a rule. It picks from any category. A rule every
  repository needs is in `baseline` only; any other is in each bundle whose repositories need it, so
  those overlap. Add one only when its repositories need a set of rules no other bundle gives.
- **Selection:** `include` takes bundles and IDs, and `exclude_rules` only IDs, because bundles
  share rules. Both are the same in the action, on the command line and in `catalog.Selection`.
  Neither takes a category, so no bundle takes a category's name.

## The action's instructions

`review.md` has these sections, in order:

| Section | Holds |
|---|---|
| Goal | The outcome, for whom, and which error is worse |
| Invariants | "Never …, because …": a rule whose breach harms someone |
| Contract | Inputs, output and when to stop for a person |
| Process | Only steps whose order matters |
| Heuristics | "Prefer …, unless …"; what would hold for any reviewer goes in `method__judging.md` |
| References | What else to read, and when |

## Code

- The package has no dependencies, because the action runs it with the runner's `python3`.
- The findings schema is draft-07 and uses only keywords that Claude Code's `--json-schema` and
  Claude's structured outputs both take, because the action holds its run to it: no `oneOf`, no
  number limits.
  It holds facts about the change, never how much a finding matters in one project.
- The action's inputs reach the script as `TOUCHSTONE_*` variables, never inside it.
- Claude may only read and comment on the one pull request; keep `dontAsk`, since the wrapped
  action's default mode can approve other tools.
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
