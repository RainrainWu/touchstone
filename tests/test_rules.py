"""The rules and bundles keep the form every reader and the exporter rely on."""

import re

import pytest

from touchstone.catalog import ROOT, load_bundles, load_rules, parse_rules

BUNDLES = load_bundles()
RULES = [rule for bundle in BUNDLES for rule in bundle.rules]
FIELDS = ["Look at", "Severity", "Except"]


def test_every_rule_is_in_one_bundle():
    assert sorted(rule.name for rule in RULES) == sorted(load_rules())


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_rule_has_a_name_a_description_and_every_field(rule):
    assert re.fullmatch(r"[a-z]+/[a-z]+(-[a-z]+)*", rule.name)
    assert not rule.body.startswith("-")
    assert re.findall(r"^- \*\*(.+?):\*\* \S", rule.body, flags=re.MULTILINE) == FIELDS


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_severity_uses_the_two_levels_only(rule):
    severity = rule.body.partition("- **Severity:**")[2].partition("- **Except:**")[0]
    assert re.search(r"must-fix|should-fix", severity)


@pytest.mark.parametrize("path", sorted((ROOT / "rules").iterdir()), ids=lambda path: path.stem)
def test_a_file_holds_the_rules_of_its_category(path):
    text = path.read_text(encoding="utf-8")
    names = [rule.name for rule in parse_rules(text)]
    assert text.startswith(f"# {path.stem.capitalize()}\n\n## ")
    assert {name.partition("/")[0] for name in names} == {path.stem}
    assert len(names) == len(set(names))


def test_markdown_lines_fit_100_characters():
    long = [line for path in ROOT.rglob("*.md") for line in path.read_text(encoding="utf-8").splitlines()]
    assert [line for line in long if len(line) > 100] == []
