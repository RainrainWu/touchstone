"""The rules: read from their categories' tables, grouped in bundles, selected, rendered as one document."""

import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/RainrainWu/touchstone"
HEADER = "| ID | Description | Where to look | Severity | Exceptions |\n|---|---|---|---|---|"


class UnknownRuleError(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    description: str
    row: str


@dataclass(frozen=True)
class Bundle:
    name: str
    purpose: str
    rules: tuple[Rule, ...]


def parse_rules(text: str) -> tuple[Rule, ...]:
    """Read a category's file: a heading, then a table with a rule per row."""
    category = text.partition("\n")[0].removeprefix("# ")
    rows = re.finditer(r"^\| ([A-Z]\d+) \| (.+?) \|.*\|$", text, flags=re.MULTILINE)
    return tuple(Rule(row[1], category, row[2], row[0]) for row in rows)


def load_rules() -> dict[str, Rule]:
    """Read every category's rules, by ID."""
    paths = sorted((ROOT / "rules").glob("*.md"))
    return {rule.id: rule for path in paths for rule in parse_rules(path.read_text(encoding="utf-8"))}


def load_bundles() -> tuple[Bundle, ...]:
    """Read every bundle with its rules, in the order bundles.toml lists them."""
    rules = load_rules()
    bundles = tomllib.loads((ROOT / "bundles.toml").read_text(encoding="utf-8"))
    return tuple(
        Bundle(name, bundle["purpose"], tuple(rules[rule] for rule in bundle["rules"]))
        for name, bundle in bundles.items()
    )


def expand(bundles: Iterable[Bundle], names: Iterable[str]) -> set[str]:
    """Turn names of bundles and IDs of rules into IDs of rules."""
    known = {rule.id: {rule.id} for bundle in bundles for rule in bundle.rules}
    known |= {bundle.name: {rule.id for rule in bundle.rules} for bundle in bundles}
    names = list(names)
    if unknown := sorted(set(names) - known.keys()):
        raise UnknownRuleError(f"no bundle or rule is called {', '.join(unknown)}; `touchstone list` shows them all")
    return {rule for name in names for rule in known[name]}


def select(bundles: Iterable[Bundle], names: Iterable[str], exclude: Iterable[str] = ()) -> tuple[Rule, ...]:
    """Pick rules by the name of a bundle or the ID of a rule, in the bundles' order."""
    bundles = tuple(bundles)
    chosen = expand(bundles, names) - expand(bundles, exclude)
    if not chosen:
        raise UnknownRuleError("no rule is selected")
    return tuple(rule for bundle in bundles for rule in bundle.rules if rule.id in chosen)


def render(rules: Iterable[Rule]) -> str:
    """Write a table of rules per category, in the order of their IDs."""
    categories: dict[str, list[Rule]] = {}
    for rule in rules:
        categories.setdefault(rule.category, []).append(rule)
    sections = [f"<!-- Exported from {SOURCE}; change the rules there. -->", "# Review criteria"]
    for category, members in categories.items():
        rows = [rule.row for rule in sorted(members, key=lambda rule: int(rule.id[1:]))]
        sections += [f"## {category}", "\n".join([HEADER, *rows])]
    return "\n\n".join(sections) + "\n"
