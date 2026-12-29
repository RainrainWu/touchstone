"""The rules and bundles keep the form every reader and the exporter rely on."""

import re

import pytest

from touchstone.catalog import HEADER, ROOT, load_bundles, load_rules, parse_rules

RULES = [rule for bundle in load_bundles() for rule in bundle.rules]


def test_every_rule_is_in_one_bundle():
    assert sorted(rule.id for rule in RULES) == sorted(load_rules())


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_rule_fills_every_column_but_the_exceptions(rule):
    _, *cells, exceptions, _ = re.split(r" ?\| ?", rule.row)
    assert len(cells) == 4
    assert all(cells)
    assert exceptions != "None"


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_severity_uses_the_two_levels_only(rule):
    assert re.match(r"(Must|Should)-fix", rule.row.split(" | ")[3])


@pytest.mark.parametrize("path", sorted((ROOT / "rules").iterdir()), ids=lambda path: path.stem)
def test_a_file_is_one_table_of_its_category_with_ids_in_order(path):
    text = path.read_text(encoding="utf-8")
    rules = parse_rules(text)
    ids = [rule.id for rule in rules]
    assert text == "\n".join([f"# {path.stem.capitalize()}\n\n{HEADER}", *(rule.row for rule in rules)]) + "\n"
    assert len({identifier[:3] for identifier in ids}) == 1
    assert ids == sorted(set(ids))


def test_no_two_categories_share_their_letters():
    assert len({rule.id[:3] for rule in RULES}) == len({rule.category for rule in RULES})


def test_markdown_lines_outside_tables_fit_100_characters():
    lines = [line for path in ROOT.rglob("*.md") for line in path.read_text(encoding="utf-8").splitlines()]
    assert [line for line in lines if len(line) > 100 and not line.startswith("|")] == []
