"""The GitHub Action's prompt and Claude Code arguments."""

import json
import secrets
import shlex
from collections.abc import Mapping

from touchstone.catalog import FINDINGS_SCHEMA, ROOT, Selection, render, select


class InputError(ValueError):
    pass


def positive_number(inputs: Mapping[str, str], variable: str, meaning: str) -> int:
    """Read an input that must be a whole number above zero."""
    value = inputs.get(variable, "").strip()
    if not value.isdecimal() or int(value) < 1:
        raise InputError(f"{meaning} must be a whole number above zero, not {value!r}")
    return int(value)


def build_prompt(inputs: Mapping[str, str]) -> str:
    """Write the review instructions, the criteria and the caller's own instructions."""
    number = positive_number(inputs, "TOUCHSTONE_PULL_REQUEST", "pull-request (empty outside pull request events)")
    names = ("INCLUDE", "EXCLUDE_RULES")
    include, exclude_rules = (tuple(inputs.get(f"TOUCHSTONE_{name}", "").split()) for name in names)
    rules = select(Selection(include, exclude_rules))
    review = (ROOT / "review.md").read_text(encoding="utf-8").replace("{number}", str(number))
    extra = inputs.get("TOUCHSTONE_EXTRA_PROMPT", "").strip()
    return "\n".join([review, render(rules), *([f"# Instructions of this repository\n\n{extra}\n"] if extra else [])])


def build_arguments(inputs: Mapping[str, str]) -> str:
    """Allow only reading the code and commenting on this pull request, and hold the answer to the findings form."""
    number = positive_number(inputs, "TOUCHSTONE_PULL_REQUEST", "pull-request")
    tools = [
        "Read",
        "Glob",
        "Grep",
        "mcp__github_inline_comment__create_inline_comment",
        *(f"Bash(gh pr {command} {number}:*)" for command in ("view", "diff", "comment")),
    ]
    turns = positive_number(inputs, "TOUCHSTONE_MAX_TURNS", "max-turns")
    schema = json.dumps(json.loads(FINDINGS_SCHEMA.read_text(encoding="utf-8")), separators=(",", ":"))
    arguments = ["--permission-mode", "dontAsk", "--max-turns", str(turns), "--allowedTools", *tools]
    arguments += ["--json-schema", schema]
    if model := inputs.get("TOUCHSTONE_CLAUDE_MODEL", "").strip():
        arguments += ["--model", model]
    return shlex.join(arguments)


def format_outputs(outputs: Mapping[str, str]) -> str:
    """Write step outputs under a random delimiter, so no value can end early or add another."""
    delimiter = f"touchstone_{secrets.token_hex(16)}"
    return "".join(f"{name}<<{delimiter}\n{value}\n{delimiter}\n" for name, value in outputs.items())
