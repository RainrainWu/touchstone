"""The rules, read from their categories' tables; the bundles that pick from them; a selection, as one document."""

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/RainrainWu/touchstone"
CATEGORIES = ("consistency", "security", "function", "practice", "verification", "interface", "utility")
DEFAULT_BUNDLE = "core"
HEADER = "| ID | Description | Where to look | Severity | Exceptions |\n|---|---|---|---|---|"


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
    """The rules a reviewer uses: whole bundles, single rules by ID, and IDs to leave out. Empty means core."""

    bundles: tuple[str, ...] = ()
    rules: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()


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


def refuse_unknown(kind: str, names: Iterable[str], known: Iterable[str]) -> None:
    """Raise when a name is not a known one."""
    if unknown := sorted(set(names) - set(known)):
        raise SelectionError(f"no {kind} is called {', '.join(unknown)}; `touchstone list` shows them all")


def select(selection: Selection) -> tuple[Rule, ...]:
    """Pick the rules of every chosen bundle and every chosen rule, each once, without the excluded ones."""
    rules, bundles = load_rules(), load_bundles()
    refuse_unknown("bundle", selection.bundles, bundles)
    refuse_unknown("rule", (*selection.rules, *selection.exclude), rules)
    names = selection.bundles or (() if selection.rules else (DEFAULT_BUNDLE,))
    chosen = {*selection.rules, *(rule for name in names for rule in bundles[name].rules)} - {*selection.exclude}
    if not chosen:
        raise SelectionError("no rule is selected")
    return tuple(rule for rule in rules.values() if rule.id in chosen)


def render(rules: Iterable[Rule]) -> str:
    """Write a table of rules per category."""
    sections = [f"<!-- Exported from {SOURCE}; change the rules there. -->", "# Review criteria"]
    for category, members in groupby(rules, key=lambda rule: rule.category):
        sections += [f"## {category}", "\n".join([HEADER, *(rule.row for rule in members)])]
    return "\n\n".join(sections) + "\n"
