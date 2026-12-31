"""The command line."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from touchstone.action import InputError, build_arguments, build_prompt, format_outputs
from touchstone.catalog import FINDINGS_SCHEMA, Selection, SelectionError, load_bundles, load_rules, render, select


def build_parser() -> argparse.ArgumentParser:
    """Define the commands and their arguments."""
    parser = argparse.ArgumentParser(prog="touchstone", description="Review criteria, exported by bundle or by rule.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list the rules and the bundles that pick from them")
    export = commands.add_parser("export", help="write the chosen rules as one Markdown document")
    options = {
        "--include": "bundles (baseline) and rule IDs (SE-001) to take; baseline when left out",
        "--exclude-rules": "rule IDs to leave out",
    }
    for option, meaning in options.items():
        export.add_argument(option, action="extend", nargs="+", default=[], metavar="name", help=meaning)
    schema = commands.add_parser("schema", help="write the JSON Schema of a review's findings")
    for command in (export, schema):
        command.add_argument("--output", type=Path, help="the file to write, instead of standard output")
        command.add_argument("--check", action="store_true", help="fail when --output differs, and write nothing")
    commands.add_parser("action", help="write the GitHub Action's step outputs, from TOUCHSTONE_* variables")
    return parser


def list_rules() -> str:
    """List each rule, then each bundle with its purpose and its rules."""
    rules = [f"{rule.id}  {rule.description}" for rule in load_rules().values()]
    bundles = [f"{name}: {bundle.purpose}\n  {' '.join(bundle.rules)}" for name, bundle in load_bundles().items()]
    return "\n".join([*rules, "", *bundles])


def write_document(document: str, output: Path | None, check: bool) -> int:
    """Write a document, or check that the file already holds it."""
    if output is None:
        print(document, end="")
    elif not check:
        output.write_text(document, encoding="utf-8")
    elif not output.is_file() or output.read_text(encoding="utf-8") != document:
        print(f"{output} differs from touchstone's: write it again without --check", file=sys.stderr)
        return 1
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code."""
    parser = build_parser()
    options = parser.parse_args(arguments)
    if options.command in ("export", "schema") and options.check and options.output is None:
        parser.error("--check needs --output")
    try:
        if options.command == "list":
            print(list_rules())
        elif options.command == "export":
            selection = Selection(tuple(options.include), tuple(options.exclude_rules))
            return write_document(render(select(selection)), options.output, options.check)
        elif options.command == "schema":
            return write_document(FINDINGS_SCHEMA.read_text(encoding="utf-8"), options.output, options.check)
        else:
            outputs = {"prompt": build_prompt(os.environ), "claude-args": build_arguments(os.environ)}
            with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as file:
                file.write(format_outputs(outputs))
    except (SelectionError, InputError) as error:
        print(f"touchstone: {error}", file=sys.stderr)
        return 2
    return 0
