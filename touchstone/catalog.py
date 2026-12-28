"""The rules: read from the bundles, selected by name, rendered as one document."""

import re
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


def parse_bundle(name: str, text: str) -> Bundle:
    """Read a bundle: its purpose under the title, then a rule per level-three heading."""
    head, *parts = re.split(r"^### ", re.sub(r"^## .*\n", "", text, flags=re.MULTILINE), flags=re.MULTILINE)
    rules = (part.partition("\n") for part in parts)
    return Bundle(
        name, " ".join(head.partition("\n")[2].split()), tuple(Rule(title, body.strip()) for title, _, body in rules)
    )


def load_bundles() -> tuple[Bundle, ...]:
    """Read every bundle, core first."""
    paths = sorted((ROOT / "bundles").glob("*.md"), key=lambda path: (path.stem != "core", path.stem))
    return tuple(parse_bundle(path.stem, path.read_text(encoding="utf-8")) for path in paths)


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
