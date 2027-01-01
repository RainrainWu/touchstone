"""The findings schema accepts what the README shows, and stays within what Claude can be held to."""

import json
import re
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft7Validator

from touchstone.catalog import FINDINGS_SCHEMA, JUDGING, OCCURRENCE, load_rules

SCHEMA = json.loads(FINDINGS_SCHEMA.read_text(encoding="utf-8"))
VALIDATOR = Draft7Validator(SCHEMA)
README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
EXAMPLE = json.loads(re.findall(r"```json\n(.*?)```", README, re.DOTALL)[0])
FIELDS = {
    "check": ["confirm"],
    "raise": ["occurrence", "problem", "consequence", "gain", "alternative"],
    "fix": ["occurrence", "problem", "consequence", "fix"],
    "clarify": ["question", "answer_changes"],
}
KEYWORDS = {
    "$schema",
    "$ref",
    "title",
    "description",
    "type",
    "const",
    "enum",
    "required",
    "items",
    "minItems",
    "anyOf",
}


VALUES = {"occurrence": "always"}


def review(handling):
    """Turn the README's finding into one with another handling."""
    example = deepcopy(EXAMPLE)
    common = {name: example["findings"][0][name] for name in ("rule", "location", "elements")}
    example["findings"] = [
        common | {"handling": handling} | {field: VALUES.get(field, "text") for field in FIELDS[handling]}
    ]
    return example


def schemas(schema):
    """List a schema and every schema inside it."""
    named = [*schema.get("properties", {}).values(), *schema.get("definitions", {}).values()]
    inner = [*named, *schema.get("anyOf", []), *([schema["items"]] if "items" in schema else [])]
    return [schema, *(found for each in inner for found in schemas(each))]


def test_accepts_the_readme_example_whose_elements_are_the_rules():
    VALIDATOR.validate(EXAMPLE)
    finding = EXAMPLE["findings"][0]
    elements = load_rules()[finding["rule"]].row.split(" | ")[2].split("<br>")
    assert [element["number"] for element in finding["elements"]] == list(range(1, len(elements) + 1))


@pytest.mark.parametrize("handling", FIELDS)
def test_accepts_each_handling_a_problem_without_a_rule_and_fields_of_ones_own(handling):
    example = review(handling)
    example["findings"][0] |= {"rule": None, "reach": "module"}
    VALIDATOR.validate(example)


@pytest.mark.parametrize(
    ("handling", "field"),
    [
        (name, field)
        for name, fields in FIELDS.items()
        for field in ["rule", "location", "elements", "handling", *fields]
    ],
)
def test_refuses_a_finding_without_one_of_its_fields(handling, field):
    example = review(handling)
    del example["findings"][0][field]
    assert not VALIDATOR.is_valid(example)


def test_takes_the_grades_of_occurrence_the_criteria_define_and_no_other():
    grades = re.findall(r"^\| ([A-Z][a-z ]+) \|", OCCURRENCE.read_text(encoding="utf-8"), re.MULTILINE)
    assert SCHEMA["definitions"]["occurrence"]["enum"] == [grade.lower() for grade in grades if grade != "Grade"]
    example = review("fix")
    example["findings"][0]["occurrence"] = "unlikely"
    assert not VALIDATOR.is_valid(example)


def test_dismisses_a_candidate_only_on_a_ground_the_method_names():
    settle = JUDGING.read_text(encoding="utf-8").partition("## Settle")[2].partition("## Handling")[0]
    grounds = {ground.lower() for ground in re.findall(r"^\d\. \*\*(.+?):\*\*", settle, re.MULTILINE)}
    assert set(SCHEMA["properties"]["dismissed"]["items"]["properties"]["ground"]["enum"]) == grounds
    example = deepcopy(EXAMPLE)
    example["dismissed"][0]["ground"] = "too small"
    assert not VALIDATOR.is_valid(example)


def test_takes_the_handlings_the_method_defines_and_no_other():
    table = JUDGING.read_text(encoding="utf-8").partition("## Handling")[2]
    handlings = [name.lower() for name in re.findall(r"^\| (\w+) \|", table, re.MULTILINE) if name != "Handling"]
    assert sorted(handlings) == sorted(FIELDS)


def test_uses_only_the_keywords_claude_can_be_held_to():
    Draft7Validator.check_schema(SCHEMA)
    assert SCHEMA["$schema"] == "http://json-schema.org/draft-07/schema#"
    for schema in schemas(SCHEMA):
        assert schema.keys() <= KEYWORDS | {"properties", "definitions"}
        assert schema.get("minItems", 1) in (0, 1)
        if "anyOf" in schema:
            assert schema.keys() <= {"anyOf", "title", "description"}
