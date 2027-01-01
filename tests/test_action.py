"""The action's prompt, its arguments and its wiring."""

import json
import re
import shlex
from pathlib import Path

import pytest
import yaml

from touchstone.catalog import FINDINGS_SCHEMA, ROOT
from touchstone.cli import main

REVIEW = ROOT / "review.md"
ACTION = yaml.safe_load((Path(__file__).parent.parent / "action.yml").read_text(encoding="utf-8"))
INPUTS = {
    "TOUCHSTONE_INCLUDE": "baseline\nweb-service UT-004",
    "TOUCHSTONE_PULL_REQUEST": "12",
    "TOUCHSTONE_MAX_TURNS": "60",
}

EXTRA = "Skip docs/."


@pytest.fixture
def run_action(monkeypatch, tmp_path):
    output = tmp_path / "output"

    def run(**inputs):
        for name, value in {**INPUTS, "GITHUB_OUTPUT": str(output), **inputs}.items():
            monkeypatch.setenv(name, value)
        code = main(["action"])
        text = output.read_text() if output.exists() else ""
        return code, dict(re.findall(r"^([\w-]+)<<(?:\w+)\n(.*?)\ntouchstone_\w+$", text, re.MULTILINE | re.DOTALL))

    return run


def test_prompt_holds_the_instructions_the_chosen_rules_and_the_extra_ones(run_action):
    code, outputs = run_action(TOUCHSTONE_EXCLUDE_RULES="UT-001", TOUCHSTONE_EXTRA_PROMPT=EXTRA)
    assert code == 0
    assert "gh pr diff 12" in outputs["prompt"]
    assert "| SE-002 |" in outputs["prompt"]
    assert "| UT-004 |" in outputs["prompt"]
    assert "| UT-001 |" not in outputs["prompt"]
    assert outputs["prompt"].rstrip().endswith(EXTRA)
    assert "{number}" not in outputs["prompt"]


def test_the_review_task_keeps_its_sections_in_order():
    headings = re.findall(r"^## (.+)$", REVIEW.read_text(encoding="utf-8"), re.MULTILINE)
    assert headings == ["Goal", "Invariants", "Contract", "Process", "Heuristics", "References"]


def test_every_section_the_review_task_refers_to_is_in_the_prompt(run_action):
    _, outputs = run_action(TOUCHSTONE_EXTRA_PROMPT=EXTRA)
    references = REVIEW.read_text(encoding="utf-8").split("## References\n")[1]
    named = set(re.findall(r'^- "(.+?)"', references, re.MULTILINE))
    assert named
    assert named <= set(re.findall(r"^#+ (.+)$", outputs["prompt"], re.MULTILINE))


def test_arguments_allow_only_reading_and_commenting_on_this_pull_request(run_action):
    _, outputs = run_action(TOUCHSTONE_CLAUDE_MODEL="some model; --allowedTools Bash")
    *arguments, model_flag, model = shlex.split(outputs["claude-args"])
    assert [model_flag, model] == ["--model", "some model; --allowedTools Bash"]
    assert arguments[:-2] == [
        "--permission-mode",
        "dontAsk",
        "--max-turns",
        "60",
        "--allowedTools",
        "Read",
        "Glob",
        "Grep",
        "mcp__github_inline_comment__create_inline_comment",
        "Bash(gh pr view 12:*)",
        "Bash(gh pr diff 12:*)",
        "Bash(gh pr comment 12:*)",
    ]


def test_the_answer_is_held_to_the_findings_schema_and_becomes_an_output(run_action):
    _, outputs = run_action()
    flag, schema = shlex.split(outputs["claude-args"])[-2:]
    assert flag == "--json-schema"
    assert json.loads(schema) == json.loads(FINDINGS_SCHEMA.read_text(encoding="utf-8"))
    assert ACTION["outputs"]["findings"]["value"] == "${{ steps.review.outputs.structured_output }}"


@pytest.mark.parametrize(
    "inputs",
    [
        {"TOUCHSTONE_PULL_REQUEST": ""},
        {"TOUCHSTONE_PULL_REQUEST": "12:*) Bash("},
        {"TOUCHSTONE_MAX_TURNS": "many"},
        {"TOUCHSTONE_INCLUDE": "baselines"},
        {"TOUCHSTONE_EXCLUDE_RULES": "web-service"},
    ],
)
def test_refuses_a_wrong_input_and_writes_no_output(run_action, inputs):
    assert run_action(**inputs) == (2, {})


def test_every_input_is_used_and_none_reaches_the_script():
    steps = ACTION["runs"]["steps"]
    used = set(re.findall(r"inputs\.([\w-]+)", str(steps)))
    assert used == set(ACTION["inputs"])
    assert all("${{" not in step.get("run", "") for step in steps)


def test_nested_actions_are_pinned_to_a_commit():
    assert all(re.search(r"@[0-9a-f]{40}$", step["uses"]) for step in ACTION["runs"]["steps"] if "uses" in step)
