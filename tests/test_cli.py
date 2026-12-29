"""Exporting and checking the criteria."""

import re
import subprocess
import sys

import pytest

from touchstone.catalog import ROOT, load_bundles
from touchstone.cli import main


def test_exports_a_bundle_and_a_single_rule_in_one_document(capsys):
    assert main(["export", "infrastructure", "SE-001"]) == 0
    document = capsys.readouterr().out
    assert document.index("\n| SE-001 | ") < document.index("\n| UT-004 | ")
    assert "| FU-004 |" not in document


def test_exports_a_category_of_two_bundles_in_one_table_by_id(capsys):
    main(["export", "core", "service"])
    document = capsys.readouterr().out
    interface = document.partition("\n## Interface\n\n")[2].partition("\n\n")[0]
    assert document.count("\n## Interface\n") == 1
    assert re.findall(r"^\| (IN-\d{3}) ", interface, re.MULTILINE) == ["IN-001", "IN-002", "IN-003", "IN-004"]


def test_excludes_a_rule(capsys):
    main(["export", "core", "--exclude", "PC-005"])
    document = capsys.readouterr().out
    assert "| PC-004 |" in document
    assert "| PC-005 |" not in document


@pytest.mark.parametrize("arguments", [["cores"], ["core", "--exclude", "PC-099"], ["core", "--exclude", "core"]])
def test_refuses_an_unknown_name_and_an_empty_choice(arguments, capsys):
    assert main(["export", *arguments]) == 2
    assert capsys.readouterr().out == ""


def test_check_passes_on_an_exported_file_and_fails_on_an_edited_or_missing_one(tmp_path):
    file = tmp_path / "criteria.md"
    command = ["export", "core", "--output", str(file)]
    assert main([*command, "--check"]) == 1
    assert not file.exists()
    assert main(command) == 0
    assert main([*command, "--check"]) == 0
    file.write_text(file.read_text().replace("Must-fix", "Should-fix", 1))
    assert main([*command, "--check"]) == 1


def test_lists_every_bundle(capsys):
    main(["list"])
    listed = capsys.readouterr().out
    assert all(f"\n{bundle.name}: " in f"\n{listed}" for bundle in load_bundles())


def test_runs_from_a_checkout_in_isolated_mode(tmp_path):
    run = subprocess.run([sys.executable, "-I", ROOT, "list"], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert run.stdout.startswith("core: ")
