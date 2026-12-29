"""The README agrees with the bundles and the example workflow."""

import re
from pathlib import Path

import pytest

from touchstone.catalog import HEADER, load_bundles, load_rules

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", load_bundles())
def test_readme_lists_every_bundle_with_its_purpose(name):
    bundle = load_bundles()[name]
    assert f"| `{name}` | {len(bundle.rules)} | {bundle.purpose} |" in README


def test_readme_shows_the_example_workflow():
    example = (ROOT / "examples/workflows/touchstone.yml").read_text(encoding="utf-8")
    assert re.sub(r"^#.*\n", "", example, flags=re.MULTILINE) in README


def test_readme_quotes_a_rule_as_it_is():
    row = re.search(rf"^{re.escape(HEADER)}\n(.*)$", README, flags=re.MULTILINE)
    assert row
    assert row[1] in {rule.row for rule in load_rules().values()}
