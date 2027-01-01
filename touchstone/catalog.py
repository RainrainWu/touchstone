"""The rules, read from their categories' tables; the bundles that pick from them; a selection, as one document."""

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/RainrainWu/touchstone"
CATEGORIES = ("consistency", "security", "function", "rigor", "verification", "interface", "utility")
DEFAULT_BUNDLE = "baseline"
FINDINGS_SCHEMA = ROOT / "findings.schema.json"
JUDGING = ROOT / "method__judging.md"
OCCURRENCE = ROOT / "criteria__occurrence.md"
COLUMNS = ("ID", "Description", "Elements", "Where to look", "Consequence", "Handling", "Exceptions")
HEADER = f"| {' | '.join(COLUMNS)} |\n|{'---|' * len(COLUMNS)}"


class SelectionError(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    description: str
    row: str


@dataclass(frozen=True)
class Bundle:
    purpose: str
    rules: tuple[str, ...]


@dataclass(frozen=True)
class Selection:
    """The rules a reviewer uses, included by bundle or ID and excluded by ID. Including nothing means baseline."""

    include: tuple[str, ...] = ()
    exclude_rules: tuple[str, ...] = ()


def parse_rules(text: str) -> tuple[Rule, ...]:
    """Read a category's file: a heading, then a table with a rule per row."""
    category = text.partition("\n")[0].removeprefix("# ")
    rows = re.finditer(r"^\| ([A-Z]{2}-\d{3}) \| (.+?) \|.*\|$", text, flags=re.MULTILINE)
    return tuple(Rule(row[1], category, row[2], row[0]) for row in rows)


def load_rules() -> dict[str, Rule]:
    """Read every category's rules, by ID, in the order of CATEGORIES."""
    texts = ((ROOT / "rules" / f"{category}.md").read_text(encoding="utf-8") for category in CATEGORIES)
    return {rule.id: rule for text in texts for rule in parse_rules(text)}


def load_bundles() -> dict[str, Bundle]:
    """Read every bundle, by name."""
    bundles = json.loads((ROOT / "bundles.json").read_text(encoding="utf-8"))
    return {name: Bundle(bundle["purpose"], tuple(bundle["rules"])) for name, bundle in bundles.items()}


def expand(names: Iterable[str]) -> set[str]:
    """Turn names of bundles and IDs of rules into IDs of rules."""
    known = {rule: (rule,) for rule in load_rules()} | {name: bundle.rules for name, bundle in load_bundles().items()}
    names = set(names)
    if unknown := sorted(names - known.keys()):
        raise SelectionError(f"no bundle or rule is called {', '.join(unknown)}; `touchstone list` shows them all")
    return {rule for name in names for rule in known[name]}


def select(selection: Selection) -> tuple[Rule, ...]:
    """Pick the included rules, each once, without the excluded ones."""
    rules, excluded = load_rules(), set(selection.exclude_rules)
    if unknown := sorted(excluded - rules.keys()):
        raise SelectionError(
            f"only rule IDs can be excluded, not {', '.join(unknown)}; `touchstone list` shows them all"
        )
    chosen = expand(selection.include or (DEFAULT_BUNDLE,)) - excluded
    if not chosen:
        raise SelectionError("no rule is selected")
    return tuple(rule for rule in rules.values() if rule.id in chosen)


def render(rules: Iterable[Rule]) -> str:
    """Write how to judge and the grades of occurrence, then a table of rules per category."""
    sections = [f"<!-- Exported from {SOURCE}; change the rules there. -->", "# Review criteria"]
    for guide in (JUDGING, OCCURRENCE):
        sections.append(re.sub(r"^#", "##", guide.read_text(encoding="utf-8").strip(), flags=re.MULTILINE))
    for category, members in groupby(rules, key=lambda rule: rule.category):
        sections += [f"## {category}", "\n".join([HEADER, *(rule.row for rule in members)])]
    return "\n\n".join(sections) + "\n"
