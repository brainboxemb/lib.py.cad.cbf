"""The code matches the API definition, in both directions.

---
architecture: [ARCH-API-01]
"""

import enum
import inspect
import re
from pathlib import Path

import pytest
import yaml

import cbf
from cbf.forge import Forge

FOLDER = Path(__file__).parents[2] / "api"
DEFINITIONS = {
    data["code"]: data
    for path in sorted(FOLDER.rglob("*.yml"))
    for data in [yaml.safe_load(path.read_text("utf-8"))]
}
KEYS = {"id", "name", "code", "summary", "parameters", "values", "returns"}
KEYS |= {"limits", "example", "rules"}
PARAMETER_KEYS = {"name", "type", "unit", "keyword", "default", "description"}


def public_code():
    """Name everything that a user of the library can call."""
    names = {f"cbf.{name}" for name in cbf.__all__ if not name.endswith("Error")}
    names.remove("cbf.Shape")  # Its methods are public; you never create one.
    methods = {f"cbf.Shape.{name}" for name in vars(cbf.Shape)}
    methods |= {f"cbf.forge.Forge.{name}" for name in vars(Forge)}
    hidden = re.compile(r".*\._(?!_(?:add|and|sub)__).*")
    return names | {"cbf.forge.Forge"} | {m for m in methods if not hidden.match(m)}


def find(code):
    first, *rest = code.removeprefix("cbf.").split(".")
    found = getattr(cbf, first)
    for name in rest:
        found = getattr(found, name)
    return found


def type_name(annotation):
    if isinstance(annotation, str):
        return annotation
    return re.sub(r"[\w.]+\.(\w+)", r"\1", inspect.formatannotation(annotation))


def test_everything_public_is_defined_and_nothing_else():
    """Test: the public names in the code and the files in api/.
    Expect: exactly the same names on both sides.
    """
    assert set(DEFINITIONS) == public_code()


@pytest.mark.parametrize("code", DEFINITIONS)
def test_the_summary_is_the_first_line_of_the_docstring(code):
    """Test: the summary in the definition and the docstring in the code.
    Expect: the same sentence.
    """
    assert inspect.getdoc(find(code)).splitlines()[0] == DEFINITIONS[code]["summary"]


@pytest.mark.parametrize("code", DEFINITIONS)
def test_only_known_fields_are_used(code):
    """Test: the fields of every definition and its parameters.
    Expect: no unknown or misspelled field, and a description for every parameter.
    """
    definition = DEFINITIONS[code]

    assert set(definition) <= KEYS
    for parameter in definition.get("parameters", []):
        assert set(parameter) <= PARAMETER_KEYS
        assert parameter["description"]


@pytest.mark.parametrize("code", DEFINITIONS)
def test_parameters_are_the_same(code):
    """Test: the parameters in the definition and in the real function.
    Expect: the same names, types, default values and order; for a list of choices, the
    same values.
    """
    found = find(code)
    if isinstance(found, enum.EnumType):
        assert [item.name for item in found] == DEFINITIONS[code]["values"]
        return
    actual = [
        (
            item.name,
            type_name(item.annotation),
            item.kind is item.KEYWORD_ONLY,
            "required" if item.default is item.empty else str(item.default),
        )
        for item in inspect.signature(found).parameters.values()
        if item.name != "self"
    ]
    defined = [
        (
            item["name"],
            item["type"],
            item.get("keyword", False),
            str(item["default"]) if "default" in item else "required",
        )
        for item in DEFINITIONS[code]["parameters"]
    ]
    assert actual == defined
