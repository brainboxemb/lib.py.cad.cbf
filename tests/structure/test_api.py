"""The code and the examples match the API definition.

---
architecture: [ARCH-API-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import ast
import enum
import inspect
import re
import sys
from pathlib import Path

import pytest
import yaml

import cbf
from cbf.forge.loader import load

FOLDER = Path(__file__).parents[2] / "api"
DEFINITIONS = {
    data["code"]: data
    for path in sorted(FOLDER.rglob("*.yml"))
    for data in [yaml.safe_load(path.read_text("utf-8"))]
}
EXAMPLES = sorted((FOLDER.parent / "examples").rglob("*.py"))
KEYS = {"id", "name", "code", "summary", "parameters", "values", "returns"}
KEYS |= {"faces", "limits", "example", "rules"}
PARAMETER_KEYS = {"name", "type", "unit", "keyword", "default", "description"}


def public_code():
    """Name everything that a user of the library can call."""
    names = {
        f"cbf.{name}" for name in cbf.__all__ if not name.endswith(("Error", "Warning"))
    }
    names -= {"cbf.Solid", "cbf.Edges", "cbf.Profile"}  # You do not make these.
    owners = ("Solid", "Edges", "Profile", "Sketch", "Plane", "forge.Forge")
    methods = {
        f"cbf.{owner}.{name}"
        for owner in owners
        for name, value in vars(find(f"cbf.{owner}")).items()
        if callable(value) or isinstance(value, staticmethod)
    }
    hidden = re.compile(r".*\._(?!_(?:add|and|sub)__).*")
    return names | {"cbf.forge.Forge"} | {m for m in methods if not hidden.match(m)}


def find(code):
    first, *rest = code.removeprefix("cbf.").split(".")
    found = getattr(cbf, first)
    for name in rest:
        found = getattr(found, name)
    return found


def choices_of(found):
    if isinstance(found, enum.EnumType):
        return found.__members__.items()
    return vars(found).items()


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
    if "values" in DEFINITIONS[code]:
        choices = [
            name for name, value in choices_of(found) if isinstance(value, found)
        ]
        assert choices == DEFINITIONS[code]["values"]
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


@pytest.mark.parametrize("name", ["Box", "Cylinder", "Cone", "Sphere", "Torus"])
def test_the_faces_are_the_same(name):
    """Test: the faces in the definition of a shape, in its class and in its node.
    Expect: the same names.
    """
    found = getattr(cbf, name)
    faces = DEFINITIONS[f"cbf.{name}"]["faces"]

    assert [item for item, value in vars(found).items() if is_face(value)] == faces
    assert list(getattr(cbf.ir, name).sides) == faces


def is_face(value):
    return isinstance(value, property)


def used_api(path):
    """Load a model file and name the API definitions that it really uses."""
    called = set()

    def remember(frame, event, _):
        if event == "call" and frame.f_back.f_code.co_filename == str(path):
            called.add(frame.f_code)

    before = sys.getprofile()
    sys.setprofile(remember)
    try:
        load(path)
    finally:
        sys.setprofile(before)
    names = {n.id for n in ast.walk(ast.parse(path.read_text("utf-8"))) if is_name(n)}
    return {
        data["id"]
        for code, data in DEFINITIONS.items()
        for found in [find(code)]
        if ("values" in data and found.__name__ in names)
        or getattr(found.__init__ if inspect.isclass(found) else found, "__code__", 0)
        in called
    }


def is_name(node):
    return isinstance(node, ast.Name)


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.stem)
def test_an_example_names_exactly_the_api_that_it_uses(path):
    """Test: the api list in the header of an example, and the functions that run
    when the example is loaded.
    Expect: the same API definitions.
    """
    docstring = ast.get_docstring(ast.parse(path.read_text("utf-8")))
    header = yaml.safe_load(docstring.partition("---\n")[2])

    assert set(header["api"]) == used_api(path)
