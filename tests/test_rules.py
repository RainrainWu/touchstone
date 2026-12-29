"""The rules and bundles keep the form every reader and the exporter rely on."""

import re

import pytest

from touchstone.catalog import CATEGORIES, DEFAULT_BUNDLE, HEADER, ROOT, load_bundles, load_rules, parse_rules

RULES = list(load_rules().values())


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
def test_handling_is_one_of_three(rule):
    assert re.match(r"(Must-fix|Should-fix|Must-check)\b", rule.row.split(" | ")[5])


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.id)
def test_elements_are_a_numbered_list(rule):
    elements = rule.row.split(" | ")[2].split("<br>")
    assert len(elements) > 1
    assert [element.partition(". ")[0] for element in elements] == [str(n + 1) for n in range(len(elements))]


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
