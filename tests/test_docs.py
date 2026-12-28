"""The README agrees with the bundles and the example workflow."""

import re
from pathlib import Path

import pytest

from touchstone.catalog import load_bundles

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("bundle", load_bundles(), ids=lambda bundle: bundle.name)
def test_readme_lists_every_bundle_with_its_number_of_rules(bundle):
    assert f"[`{bundle.name}`](touchstone/bundles/{bundle.name}.md) | {len(bundle.rules)} |" in README


def test_readme_shows_the_example_workflow():
    example = (ROOT / "examples/workflows/touchstone.yml").read_text(encoding="utf-8")
    assert re.sub(r"^#.*\n", "", example, flags=re.MULTILINE) in README


def test_readme_quotes_a_rule_as_it_is():
    quote = "\n".join(re.findall(r"^> ?(.*)$", README, flags=re.MULTILINE))
    assert quote.removeprefix("### ") in {f"{rule.name}\n{rule.body}" for b in load_bundles() for rule in b.rules}
