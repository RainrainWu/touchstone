"""The command line."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from touchstone.action import InputError, build_arguments, build_prompt, format_outputs
from touchstone.catalog import Selection, SelectionError, load_bundles, load_rules, render, select


def build_parser() -> argparse.ArgumentParser:
    """Define the commands and their arguments."""
    parser = argparse.ArgumentParser(prog="touchstone", description="Review criteria, exported by bundle or by rule.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list the rules and the bundles that pick from them")
    export = commands.add_parser("export", help="write the chosen rules as one Markdown document")
    export.add_argument(
        "--bundles", action="extend", nargs="+", default=[], metavar="name", help="whole bundles, such as core"
    )
    export.add_argument(
        "--rules", action="extend", nargs="+", default=[], metavar="ID", help="single rules, such as SE-001"
    )
    export.add_argument("--exclude", action="extend", nargs="+", default=[], metavar="ID", help="rules to leave out")
    export.add_argument("--output", type=Path, help="the file to write, instead of standard output")
    export.add_argument("--check", action="store_true", help="fail when --output differs, and write nothing")
    commands.add_parser("action", help="write the GitHub Action's step outputs, from TOUCHSTONE_* variables")
    return parser


def list_rules() -> str:
    """List each rule, then each bundle with its purpose and its rules."""
    rules = [f"{rule.id}  {rule.description}" for rule in load_rules().values()]
    bundles = [f"{name}: {bundle.purpose}\n  {' '.join(bundle.rules)}" for name, bundle in load_bundles().items()]
    return "\n".join([*rules, "", *bundles])


def export_rules(selection: Selection, output: Path | None, check: bool) -> int:
    """Write the chosen rules, or check that the file already holds them."""
    document = render(select(selection))
    if output is None:
        print(document, end="")
    elif not check:
        output.write_text(document, encoding="utf-8")
    elif not output.is_file() or output.read_text(encoding="utf-8") != document:
        print(f"{output} differs from touchstone's rules: export it again without --check", file=sys.stderr)
        return 1
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code."""
    parser = build_parser()
    options = parser.parse_args(arguments)
    if options.command == "export" and options.check and options.output is None:
        parser.error("--check needs --output")
    try:
        if options.command == "list":
            print(list_rules())
        elif options.command == "export":
            selection = Selection(tuple(options.bundles), tuple(options.rules), tuple(options.exclude))
            return export_rules(selection, options.output, options.check)
        else:
            outputs = {"prompt": build_prompt(os.environ), "claude-args": build_arguments(os.environ)}
            with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as file:
                file.write(format_outputs(outputs))
    except (SelectionError, InputError) as error:
        print(f"touchstone: {error}", file=sys.stderr)
        return 2
    return 0
