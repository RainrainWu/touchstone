# touchstone

Review criteria for AI and human code reviewers: what to look for, where, how severe, and when it is
fine. Import the rules you need, or let the built-in GitHub Action review with them.

A touchstone is the dark stone that shows how pure gold is by the streak it leaves. These rules do
the same for a change.

> ### function/error-handling
> The change's own errors are not raised correctly, or carry no information.
> - **Look at:** raise sites and error paths: failures classified (transient or permanent, the
>   caller's or ours) and handled where someone can act on them, the original cause kept, and no
>   catch so broad that it hides real errors.
> - **Severity:** must-fix when a failure is swallowed or misreported; should-fix when only the
>   message lacks context.
> - **Except:** errors the repository deliberately converts at one boundary.
> - **Report:** `except Exception: return []` makes an outage look like "no results".
> - **Skip:** the API layer maps every domain error to a status code in one place.

An AI model applies the rules by judgment. They are not a linter, and two runs can differ.

## Bundles

| Bundle | Rules | Covers | For |
|---|---|---|---|
| [`core`](touchstone/bundles/core.md) | 18 | Consistency, leaked secrets, function, practice, tests, wrong calls | Every repository |
| [`service`](touchstone/bundles/service.md) | 7 | Authorization, input validation, external clients, logs, metrics, migrations | Backend services, APIs, workers |
| [`infrastructure`](touchstone/bundles/infrastructure.md) | 4 | Pinned sources, valid inputs, environments in step, deployment flow | Terraform, workflow definitions |

Each rule lives in one bundle, so bundles add up without overlap. Everywhere below, name a whole
bundle or a single rule such as `security/leaked-secret`.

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
          rules: core service
          anthropic-api-key: ${{ secrets.ANTHROPIC_API_KEY }}
```

It comments on each line at fault, with the severity and the rule, then sums up in one comment. It
never approves, blocks or changes code.

| To | Set |
|---|---|
| choose the criteria | `rules` (default `core`) and `exclude`: bundles or rules, split by spaces or lines |
| state an exception | `extra-prompt`, by rule name: `Treat verification/untested-logic as should-fix.` |
| tune the run | `claude-model`, `max-turns` |
| sign in another way | `claude-code-oauth-token`, or the keyless `anthropic-federation-*` inputs |

[`action.yml`](action.yml) lists every input and output. The action adds the criteria to
[`anthropics/claude-code-action`](https://github.com/anthropics/claude-code-action), pinned to a
commit, and lets Claude only read the code and comment on that pull request. Pull requests from
forks are skipped, because their text is untrusted; the step then passes without a review.

## Import the rules

Export the rules you need as one Markdown document, with [uv](https://docs.astral.sh/uv/):

```bash
alias touchstone='uvx --from git+https://github.com/RainrainWu/touchstone@v1 touchstone'
touchstone list
touchstone export core infrastructure/unpinned-source --output docs/review-criteria.md
touchstone export core --exclude practice/type-annotation --output docs/review-criteria.md
```

Keep the copy as it is. In CI, run the same command with `--check` at a pinned release (`@v1.0.0`):
it fails when someone edits the copy, or raises the release without exporting again.

Then point your reviewer at the file:

- **A Claude Code skill or agent:** link it as a reference to read when reviewing.
- **Claude Code Review:** export it to the repository root, and include it in `REVIEW.md` with a
  line that holds only `@review-criteria.md`
  ([documentation](https://code.claude.com/docs/en/code-review-customize)).
- **GitHub Copilot code review:** put it in `.github/instructions/<name>.instructions.md`, under
  frontmatter with `applyTo: "**"`
  ([documentation](https://docs.github.com/en/copilot/how-tos/custom-instructions/adding-repository-custom-instructions-for-github-copilot)).
  `--check` cannot compare that file, because of the frontmatter.

Write exceptions in your own instructions, by rule name: `Ignore practice/type-annotation in
scripts/.`
