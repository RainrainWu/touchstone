"""The rules and bundles keep the form every reader and the exporter rely on."""

import re

import pytest

from touchstone.catalog import (
    CATEGORIES,
    DEFAULT_BUNDLE,
    HEADER,
    OCCURRENCE,
    ROOT,
    load_bundles,
    load_rules,
    parse_rules,
)

RULES = list(load_rules().values())


def is_numbered(items):
    return [item.partition(". ")[0] for item in items] == [str(number) for number, _ in enumerate(items, 1)]


def test_every_category_is_read():
    assert {path.stem for path in (ROOT / "rules").iterdir()} == set(CATEGORIES)


def test_bundles_hold_every_rule_and_only_rules_that_exist():
    assert {rule for bundle in load_bundles().values() for rule in bundle.rules} == {rule.id for rule in RULES}


@pytest.mark.parametrize("name", sorted(load_bundles().keys() - {DEFAULT_BUNDLE}))
def test_no_bundle_repeats_the_baseline(name):
    bundles = load_bundles()
    assert not set(bundles[name].rules) & set(bundles[DEFAULT_BUNDLE].rules)


@pytest.mark.parametrize("name", load_bundles())
def test_a_bundle_lists_each_rule_once_in_the_order_of_an_export(name):
    rules = load_bundles()[name].rules
    assert list(rules) == [rule.id for rule in RULES if rule.id in rules]


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_rule_fills_every_column_but_the_exceptions(rule):
    _, *cells, exceptions, _ = re.split(r" ?\| ?", rule.row)
    assert len(cells) == 6
    assert all(cells)
    assert exceptions != "None"


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_handling_is_one_of_three_or_a_numbered_list_from_the_lowest_priority(rule):
    handling = rule.row.split(" | ")[5]
    items = handling.split("<br>")
    assert len(items) == 1 or is_numbered(items)
    names = [re.split(r"\W", item.partition(". ")[2] if len(items) > 1 else item)[0] for item in items]
    assert names == [name for name in ("Check", "Raise", "Fix") if name in names]
    assert not re.search(r"; (raise|fix)\b", handling)


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_handling_names_only_a_grade_of_occurrence_that_exists(rule):
    grades = set(re.findall(r"occurrence is ([A-Z][a-z ]+?)(?:<br>| \|)", rule.row))
    assert all(f"| {grade} |" in OCCURRENCE.read_text(encoding="utf-8") for grade in grades)
    assert len(grades) == rule.row.count("occurrence is")


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_elements_are_a_numbered_list(rule):
    elements = rule.row.split(" | ")[2].split("<br>")
    assert len(elements) > 1
    assert is_numbered(elements)


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_signals_are_a_bulleted_list(rule):
    signals = rule.row.split(" | ")[3].split("<br>")
    assert all(re.fullmatch(r"• [A-Z].*[^.;]", signal) for signal in signals)


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_a_rule_never_refers_to_another(rule):
    assert re.findall(r"\b[A-Z]{2}-\d{3}\b", rule.row) == [rule.id]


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
