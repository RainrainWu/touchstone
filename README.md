# touchstone

Review criteria for AI and human code reviewers: what makes a violation, where to look, what it
leads to, how to handle it, and when it is fine. Import the rules you need, or let the built-in
GitHub Action review with them.

A touchstone is the dark stone that shows how pure gold is by the streak it leaves. These rules do
the same for a change.

| ID | Description | Elements | Where to look | Consequence | Handling | Exceptions |
|---|---|---|---|---|---|---|
| FU-005 | The change's own errors are not raised correctly, or carry no information | 1. The changed code raises or receives an error<br>2. The error is swallowed, misclassified, or lacks its cause or context | Raise sites and error paths: failures classified (transient or permanent, the caller's or ours) and handled where someone can act on them; the original cause kept; no catch so broad that it hides real errors | Nobody notices the failure, or nobody can find its cause | Must-fix when a failure is swallowed or misreported; should-fix when only the message lacks context | Errors the repository deliberately converts at one boundary |

A change breaks a rule when it meets every element and no exception applies.

| Handling | Meaning |
|---|---|
| Must-fix | Fix it before merging: it does harm, or costs upkeep and gains nothing, however small it is |
| Should-fix | Fix it, now or in a follow-up: leaving it has a gain to weigh against its cost |
| Must-check | The change alone cannot tell, so its author confirms before merging. Not a defect, and it never blocks |

How much a violation matters in your project, how far it reaches and when to send a change back are
yours to decide. An AI model applies the rules by judgment: they are not a linter, and two runs can
differ.

## Choose the rules

A **category** says what kind of violation a rule is; [`touchstone/rules/`](touchstone/rules) holds
a table per category. Two are easy to mix up:

- **Consistency** compares a change with what is around it: one way to do a thing, in one place.
  Code can be right and still break it, and its readers have to keep adjusting.
- **Rigor** looks at the implementation itself: correct, precise and with nothing to spare.

A **bundle** says what kind of repository needs a rule, from any category. Start from `baseline`,
then add the others that fit: each holds only what `baseline` does not.
[`touchstone/bundles.json`](touchstone/bundles.json) lists their rules.

| Bundle | Rules | For |
|---|---|---|
| `baseline` | 27 | Every repository: consistency, leaked secrets, wide access, function, rigor, tests and wrong calls |
| `web-service` | 6 | Systems that serve over a network, their background jobs and event consumers included |
| `deployment` | 5 | Deployment and workflow definitions, infrastructure code and data migrations |

Two fields choose the rules, in the action and on the command line. Each takes any mix of bundles
and rule IDs, such as `baseline web-service UT-004`, but never a whole category:

| Field | Holds |
|---|---|
| `include` | What to review with; `baseline` when you leave it out. A rule chosen twice counts once |
| `exclude` | What to leave out, even when `include` names it |

## Review pull requests

Add the secret `ANTHROPIC_API_KEY`, then this workflow
([`examples/workflows/touchstone.yml`](examples/workflows/touchstone.yml)):

```yaml
name: touchstone
on:
  pull_request:
    types: [opened, reopened, ready_for_review]

permissions:
  contents: read
  pull-requests: write

jobs:
  review:
    if: ${{ !github.event.pull_request.draft && github.actor != 'dependabot[bot]' }}
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v7
      - uses: RainrainWu/touchstone@v1
        with:
          include: baseline web-service
          anthropic-api-key: ${{ secrets.ANTHROPIC_API_KEY }}
```

It comments on each line at fault, with its handling and the rule, then sums up in one comment. It
never approves, blocks or changes code.

| To | Set |
|---|---|
| choose the rules | `include` and `exclude`, each split by spaces or lines |
| state an exception | `extra-prompt`, by ID: `Treat VE-001 as should-fix.` |
| tune the run | `claude-model`, `max-turns` |
| sign in another way | `claude-code-oauth-token`, or the keyless `anthropic-federation-*` inputs |

[`action.yml`](action.yml) lists every input and output. The action wraps
[`anthropics/claude-code-action`](https://github.com/anthropics/claude-code-action), pinned to a
commit, and lets Claude only read the code and comment on that pull request. It skips pull requests
from forks, whose text is untrusted; the step then passes without a review.

## Import the rules

Export the rules you need as one Markdown document, with [uv](https://docs.astral.sh/uv/):

```bash
alias touchstone='uvx --from git+https://github.com/RainrainWu/touchstone@v1 touchstone'
touchstone list
touchstone export --include baseline web-service --output docs/review-criteria.md
touchstone export --include baseline UT-004 --exclude RI-005 --output docs/review-criteria.md
```

Keep the copy as it is. In CI, run the same command with `--check` at a pinned release (`@v1.0.0`):
it fails when someone edits the copy, or raises the release without exporting again.

An export holds the violations only, so say how to judge with them in your reviewer's own
instructions, and point it at the file:

- **A Claude Code skill or agent:** link it as a reference to read when reviewing.
- **Claude Code Review:** export it to the repository root, and include it in `REVIEW.md` with a
  line that holds only `@review-criteria.md`
  ([documentation](https://code.claude.com/docs/en/code-review-customize)).
- **GitHub Copilot code review:** put it in `.github/instructions/<name>.instructions.md`, under
  frontmatter with `applyTo: "**"`
  ([documentation](https://docs.github.com/en/copilot/how-tos/custom-instructions/adding-repository-custom-instructions-for-github-copilot)).
  `--check` cannot compare that file, because of the frontmatter.

Write exceptions in your own instructions, by ID: `Ignore RI-005 in scripts/.`
