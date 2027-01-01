"""Exporting and checking the criteria."""

import re
import subprocess
import sys

import pytest

from touchstone.catalog import CATEGORIES, ROOT, load_bundles, load_rules
from touchstone.cli import main


def exported(capsys, *arguments):
    assert main(["export", *arguments]) == 0
    return re.findall(r"^\| ([A-Z]{2}-\d{3}) ", capsys.readouterr().out, re.MULTILINE)


def test_exports_the_rules_of_several_bundles_and_single_ones_once_each(capsys):
    bundles = load_bundles()
    rules = exported(capsys, "--include", "web-service", "UT-001", "UT-004", "--include", "deployment")
    assert "UT-001" in bundles["web-service"].rules
    assert "UT-004" in bundles["deployment"].rules
    assert sorted(rules) == sorted({*bundles["web-service"].rules, *bundles["deployment"].rules})


def test_exports_a_table_per_category_in_order(capsys):
    main(["export", "--include", "baseline", "web-service"])
    headings = re.findall(r"^## (.+)$", capsys.readouterr().out, re.MULTILINE)
    assert headings == ["How to judge", "Occurrence", *(category.capitalize() for category in CATEGORIES)]


def test_exports_single_rules_without_a_bundle(capsys):
    assert exported(capsys, "--include", "UT-004", "SE-001") == ["SE-001", "UT-004"]


def test_exports_the_baseline_when_nothing_is_chosen(capsys):
    assert exported(capsys) == list(load_bundles()["baseline"].rules)


def test_exports_a_rule_that_two_bundles_share_once(capsys):
    bundles = load_bundles()
    shared = {*bundles["web-service"].rules} & {*bundles["event-driven"].rules}
    rules = exported(capsys, "--include", "web-service", "event-driven")
    assert shared
    assert sorted(rules) == sorted({*bundles["web-service"].rules, *bundles["event-driven"].rules})


def test_excludes_rules_from_what_is_included(capsys):
    rules = exported(capsys, "--include", "baseline", "--exclude-rules", "RI-005", "CO-001")
    assert set(rules) == set(load_bundles()["baseline"].rules) - {"RI-005", "CO-001"}


@pytest.mark.parametrize("name", load_bundles())
def test_refuses_to_exclude_a_bundle(name, capsys):
    assert main(["export", "--include", "SE-001", "UT-004", "--exclude-rules", name]) == 2
    assert name in capsys.readouterr().err


@pytest.mark.parametrize(
    "arguments",
    [["--include", "baselines"], ["--exclude-rules", "RI-099"], ["--include", "SE-001", "--exclude-rules", "SE-001"]],
)
def test_refuses_an_unknown_name_and_an_empty_choice(arguments, capsys):
    assert main(["export", *arguments]) == 2
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("field", ["--include", "--exclude-rules"])
@pytest.mark.parametrize("category", CATEGORIES)
def test_refuses_a_whole_category(field, category):
    assert main(["export", field, category]) == 2


@pytest.mark.parametrize("command", [["export", "--include", "baseline"], ["schema"]])
def test_check_passes_on_a_written_file_and_fails_on_an_edited_or_missing_one(command, tmp_path):
    file = tmp_path / "written"
    command = [*command, "--output", str(file)]
    assert main([*command, "--check"]) == 1
    assert not file.exists()
    assert main(command) == 0
    assert main([*command, "--check"]) == 0
    file.write_text(file.read_text() + "edited")
    assert main([*command, "--check"]) == 1


def test_lists_every_rule_and_bundle(capsys):
    main(["list"])
    listed = capsys.readouterr().out
    assert all(f"\n{name}: " in listed for name in load_bundles())
    assert all(rule.description in listed for rule in load_rules().values())


def test_runs_from_a_checkout_in_isolated_mode(tmp_path):
    run = subprocess.run([sys.executable, "-I", ROOT, "list"], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert run.stdout.startswith("CO-001  ")
