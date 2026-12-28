"""The bundles keep the form every reader and the exporter rely on."""

import re
from itertools import groupby

import pytest

from touchstone.catalog import ROOT, load_bundles

BUNDLES = load_bundles()
RULES = [rule for bundle in BUNDLES for rule in bundle.rules]
FIELDS = ["Look at", "Severity", "Except", "Report", "Skip"]


def test_rule_names_are_unique():
    names = [rule.name for rule in RULES]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_rule_has_a_name_a_description_and_every_field(rule):
    assert re.fullmatch(r"[a-z]+/[a-z]+(-[a-z]+)*", rule.name)
    assert not rule.body.startswith("-")
    assert re.findall(r"^- \*\*(.+?):\*\* \S", rule.body, flags=re.MULTILINE) == FIELDS


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_severity_uses_the_two_levels_only(rule):
    severity = rule.body.partition("- **Severity:**")[2].partition("- **Except:**")[0]
    assert re.search(r"must-fix|should-fix", severity)


@pytest.mark.parametrize("bundle", BUNDLES, ids=lambda bundle: bundle.name)
def test_rules_sit_under_their_category(bundle):
    text = (ROOT / "bundles" / f"{bundle.name}.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (.+)$", text, flags=re.MULTILINE)
    assert headings == [category.capitalize() for category, _ in groupby(bundle.rules, key=lambda rule: rule.category)]
    assert bundle.purpose


def test_markdown_lines_fit_100_characters():
    long = [line for path in ROOT.rglob("*.md") for line in path.read_text(encoding="utf-8").splitlines()]
    assert [line for line in long if len(line) > 100] == []
