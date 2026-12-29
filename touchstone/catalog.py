"""The rules: read from their categories' files, grouped in bundles, selected by name, rendered as one document."""

import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/RainrainWu/touchstone"


class UnknownNameError(ValueError):
    pass


@dataclass(frozen=True)
class Rule:
    name: str
    body: str

    @property
    def category(self) -> str:
        return self.name.partition("/")[0]


@dataclass(frozen=True)
class Bundle:
    name: str
    purpose: str
    rules: tuple[Rule, ...]


def parse_rules(text: str) -> tuple[Rule, ...]:
    """Read a category's file: a rule per level-two heading."""
    parts = (part.partition("\n") for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:])
    return tuple(Rule(name, body.strip()) for name, _, body in parts)


def load_rules() -> dict[str, Rule]:
    """Read every category's rules, by name."""
    paths = sorted((ROOT / "rules").glob("*.md"))
    return {rule.name: rule for path in paths for rule in parse_rules(path.read_text(encoding="utf-8"))}


def load_bundles() -> tuple[Bundle, ...]:
    """Read every bundle with its rules, in the order bundles.toml lists them."""
    rules = load_rules()
    bundles = tomllib.loads((ROOT / "bundles.toml").read_text(encoding="utf-8"))
    return tuple(
        Bundle(name, bundle["purpose"], tuple(rules[rule] for rule in bundle["rules"]))
        for name, bundle in bundles.items()
    )


def expand(bundles: Iterable[Bundle], names: Iterable[str]) -> set[str]:
    """Turn names of bundles and rules into names of rules."""
    known = {rule.name: {rule.name} for bundle in bundles for rule in bundle.rules}
    known |= {bundle.name: {rule.name for rule in bundle.rules} for bundle in bundles}
    names = list(names)
    if unknown := sorted(set(names) - known.keys()):
        raise UnknownNameError(f"no bundle or rule is named {', '.join(unknown)}; `touchstone list` shows them all")
    return {rule for name in names for rule in known[name]}


def select(bundles: Iterable[Bundle], names: Iterable[str], exclude: Iterable[str] = ()) -> tuple[Rule, ...]:
    """Pick rules by the name of a bundle or a rule, in the bundles' order."""
    bundles = tuple(bundles)
    chosen = expand(bundles, names) - expand(bundles, exclude)
    if not chosen:
        raise UnknownNameError("no rule is selected")
    return tuple(rule for bundle in bundles for rule in bundle.rules if rule.name in chosen)


def render(rules: Iterable[Rule]) -> str:
    """Write the guide, then the rules by category."""
    categories: dict[str, list[Rule]] = {}
    for rule in rules:
        categories.setdefault(rule.category, []).append(rule)
    guide = (ROOT / "guide.md").read_text(encoding="utf-8").strip()
    sections = [f"<!-- Exported from {SOURCE}; change the rules there. -->", "# Review criteria", guide]
    for category, members in categories.items():
        sections.append(f"## {category.capitalize()}")
        sections += [f"### {rule.name}\n{rule.body}" for rule in members]
    return "\n\n".join(sections) + "\n"
