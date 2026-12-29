# AGENTS.md

touchstone holds review criteria, a command that exports them and a GitHub Action that reviews with
them. It is public: never write a company's code, names or systems here.

| Part | Where |
|---|---|
| Rules, one file per category | `touchstone/rules/` |
| Which rules each bundle holds | `touchstone/bundles.toml` |
| How to judge with them, at the top of every export | `touchstone/guide.md` |
| The action's own instructions to Claude | `touchstone/review.md` |
| Reading, selecting and rendering rules, without side effects | `touchstone/catalog.py` |
| The action's prompt and tool permissions | `touchstone/action.py` |
| Command line | `touchstone/cli.py` |
| Action | `action.yml`, wrapping `anthropics/claude-code-action` |

## Rules

- A rule is `## category/name`, a sentence, then `Look at`, `Severity` and `Except`, in that order.
  The name and the sentence state the violation. It holds no examples.
- A rule lives in one bundle, and a name stays: other repositories refer to it. Renaming or removing
  one is a major release.
- What applies to every rule goes in `guide.md`; what applies only when the action runs goes in
  `review.md`.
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
