# touchstone

Review criteria for AI and human code reviewers: what makes a violation, where to look, what it
leads to, how to handle it, and when it is fine. Import the rules you need, or let the built-in
GitHub Action review with them.

A touchstone is the dark stone that shows how pure gold is by the streak it leaves. These rules do
the same for a change.

| ID | Description | Elements | Where to look | Consequence | Handling | Exceptions |
|---|---|---|---|---|---|---|
| FU-005 | The change's own errors are not raised correctly, or carry no information | 1. The changed code raises or receives an error<br>2. The error is swallowed, misclassified, or lacks its cause or context | Raise sites and error paths: failures classified (transient or permanent, the caller's or ours) and handled where someone can act on them; the original cause kept; no catch so broad that it hides real errors | Nobody notices the failure, or nobody can find its cause | Fix, always | Errors the repository deliberately converts at one boundary |

A change breaks a rule when it meets every element and no exception applies.

| Handling | Meaning |
|---|---|
| Check | Only a fact outside the change can settle it: the author confirms it before merging. Not a defect |
| Raise | Leaving it has a gain as well as a cost, or another way is worth considering: say both sides, and the author decides |
| Fix | It does harm, is hard to undo later, or gains nothing, however small it is: change it before merging |

They run from the lowest priority to the highest. A rule that lists several does too: take the last
one whose condition holds.

Each violation to raise or fix also gets a grade for when it does its harm. Every export holds
[`touchstone/criteria__occurrence.md`](touchstone/criteria__occurrence.md), which defines the grades. A
grade never decides whether to report.

A reviewer who cannot tell whether an element is met, because it depends on an intent written
nowhere, asks the author to **clarify** it first, and says what the answer would change.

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
then add every other one that fits: each holds only what `baseline` does not, and they share the
rules that more than one kind needs. [`touchstone/bundles.json`](touchstone/bundles.json) lists the
rules of each.

| Bundle | Rules | For |
|---|---|---|
| `baseline` | 27 | Every repository: consistency, leaked secrets, wide access, function, rigor, tests and wrong calls |
| `web-service` | 7 | Systems that answer requests over a network |
| `event-driven` | 7 | Systems that handle events or messages, or run jobs in the background |
| `deployment` | 5 | Deployment and workflow definitions, infrastructure code and data migrations |

Two fields choose the rules, in the action and on the command line. Neither takes a category:

| Field | Holds |
|---|---|
| `include` | Any mix of bundles and rule IDs, such as `baseline web-service UT-004`; `baseline` when you leave it out. A rule chosen twice counts once |
| `exclude_rules` (`--exclude-rules` on the command line) | Rule IDs to leave out, even when `include` names them. Never a bundle, which would also take away rules that another one shares |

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
never approves, blocks or changes code. Its output `findings` holds the same as JSON, for
[your own steps](#read-the-findings).

| To | Set |
|---|---|
| choose the rules | `include` and `exclude_rules`, each split by spaces or lines |
| state an exception | `extra-prompt`, by ID: `Raise VE-001, whatever its handling says.` |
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
touchstone export --include baseline UT-004 --exclude-rules RI-005 --output docs/review-criteria.md
```

Keep the copy as it is. In CI, run the same command with `--check` at a pinned release (`@v1.0.0`):
it fails when someone edits the copy, or raises the release without exporting again.

An export holds only the violations and the grades of occurrence, so say how to judge with them in
your reviewer's own instructions, and point it at the file:

- **A Claude Code skill or agent:** link it as a reference to read when reviewing.
- **Claude Code Review:** export it to the repository root, and include it in `REVIEW.md` with a
  line that holds only `@review-criteria.md`
  ([documentation](https://code.claude.com/docs/en/code-review-customize)).
- **GitHub Copilot code review:** put it in `.github/instructions/<name>.instructions.md`, under
  frontmatter with `applyTo: "**"`
  ([documentation](https://docs.github.com/en/copilot/how-tos/custom-instructions/adding-repository-custom-instructions-for-github-copilot)).
  `--check` cannot compare that file, because of the frontmatter.

Write exceptions in your own instructions, by ID: `Ignore RI-005 in scripts/.`

## Read the findings

[`touchstone/findings.schema.json`](touchstone/findings.schema.json) is a JSON Schema for what a
review found, so that a tool or another agent can read it without interpreting prose. The action
gives it as its output `findings`, empty when it skips a pull request. Give the action's step an
`id`, here `review`, and pass the output as a variable, never inside a script, because it quotes the
change:

```yaml
      - if: ${{ steps.review.outputs.findings }}
        env:
          FINDINGS: ${{ steps.review.outputs.findings }}
        run: jq -r '.findings[] | "\(.handling) \(.rule) \(.location.path):\(.location.start_line)"' <<< "$FINDINGS"
```

For a reviewer of your own, write the schema to your repository, tell the reviewer to answer in it,
and keep it current with `--check`:

```bash
touchstone schema --output docs/findings.schema.json
```

```json
{
  "commit": "3f1c0d9a7b52e84c6d0f9e1a2b7c4d5e6f708192",
  "findings": [
    {
      "rule": "FU-007",
      "handling": "fix",
      "location": { "path": "src/consumer.py", "start_line": 42, "end_line": 45 },
      "elements": [
        { "number": 1, "fact": "The queue can deliver a message twice", "reference": "infra/queue.tf:12" },
        { "number": 2, "fact": "Each run inserts a new row", "reference": "src/consumer.py:44" }
      ],
      "occurrence": "normal use",
      "problem": "A message delivered twice is stored twice",
      "consequence": "The daily total is too high, and no error shows it",
      "fix": "Skip a message whose ID is already stored"
    }
  ],
  "exceptions": []
}
```

| Field | Holds |
|---|---|
| `rule` | The ID, or `null` for a problem no rule covers. `touchstone list` gives its description |
| `elements` | What meets each element, and where to see it: `path:line`, or the address of a document |
| `handling` | `check`, `raise`, `fix` or `clarify`, which decides the fields below |
| `exceptions` | Places that meet a rule's elements, but where one of its exceptions applies |

| Handling | Also holds |
|---|---|
| `check` | `confirm` |
| `raise` | `occurrence`, `problem`, `consequence`, `gain`, `alternative` |
| `fix` | `occurrence`, `problem`, `consequence`, `fix` |
| `clarify` | `question`, `answer_changes` |

Every field is required. You can add your own, such as how far a finding reaches; ignore any you do
not know.
