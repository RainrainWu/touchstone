"""Exporting and checking the criteria."""

import subprocess
import sys

import pytest

from touchstone.catalog import ROOT
from touchstone.cli import main


def test_exports_a_bundle_and_a_single_rule_in_one_document(capsys):
    assert main(["export", "infrastructure", "security/leaked-secret"]) == 0
    document = capsys.readouterr().out
    assert document.index("### security/leaked-secret") < document.index("### infrastructure/unpinned-source")
    assert "**Must-fix:**" in document
    assert "### function/regression" not in document


def test_exports_a_category_of_two_bundles_under_one_heading(capsys):
    main(["export", "core", "service"])
    document = capsys.readouterr().out
    assert document.count("\n## Interface\n") == 1


def test_excludes_a_rule(capsys):
    main(["export", "core", "--exclude", "practice/type-annotation"])
    document = capsys.readouterr().out
    assert "### practice/loose-type" in document
    assert "### practice/type-annotation" not in document


@pytest.mark.parametrize(
    "arguments", [["cores"], ["core", "--exclude", "practice/typo"], ["core", "--exclude", "core"]]
)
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
    file.write_text(file.read_text().replace("must-fix", "should-fix", 1))
    assert main([*command, "--check"]) == 1


def test_lists_every_bundle(capsys):
    main(["list"])
    listed = capsys.readouterr().out
    assert all(f"\n{path.stem}: " in f"\n{listed}" for path in (ROOT / "bundles").glob("*.md"))


def test_runs_from_a_checkout_in_isolated_mode(tmp_path):
    run = subprocess.run([sys.executable, "-I", ROOT, "list"], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert run.stdout.startswith("core: ")
