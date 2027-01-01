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
KEYS |= {"faces", "limits", "example", "rules", "design"}
PARAMETER_KEYS = {"name", "type", "unit", "keyword", "default", "description"}


def public_code():
    """Name everything that a user of the library can call."""
    names = {
        f"cbf.{name}" for name in cbf.__all__ if not name.endswith(("Error", "Warning"))
    }
    # You do not make these yourself.
    names -= {"cbf.Edges", "cbf.Profile", "cbf.Swept"}
    # Modules; every function in them has its own definition.
    names -= {"cbf.cadmath", "cbf.helpers"}
    names |= {f"cbf.cadmath.{name}" for name in cbf.cadmath.__all__}
    names |= {f"cbf.helpers.{name}" for name in cbf.helpers.__all__}
    owners = ("Solid", "Edges", "Profile", "Outline", "Sketch", "Swept", "Plane")
    owners += ("Component", "Dovetail")
    owners += ("forge.Forge",)
    methods = {
        f"cbf.{owner}.{name}"
        for owner in owners
        for name, value in vars(find(f"cbf.{owner}")).items()
        if (callable(value) or isinstance(value, staticmethod))
        and value is not cbf.Component._refuse  # Only there to explain a mistake.
    }
    classes = {"cbf.forge.Forge", "cbf.backends.SolidCraft", "cbf.backends.MitCad"}
    classes.add("cbf.backends.Message")
    classes |= {"cbf.forge.ListedFile", "cbf.forge.ListedImport"}
    hidden = re.compile(r".*\._(?!_(?:add|and|sub)__).*")
    return names | classes | {m for m in methods if not hidden.match(m)}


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
    """Checks that no public function is missing in the API definition, and that no
    definition describes something that does not exist.

    ---
    given: the public names in the code and the files in api/.
    expect: exactly the same names on both sides.
    """
    assert set(DEFINITIONS) == public_code()


def test_a_folder_of_operations_has_only_operations():
    """Checks that an author does not find an option, such as Thread, between the
    operations that take it.

    ---
    given: every definition in a folder with the name operations.
    expect: a function of a class, such as Solid.split.
    """
    paths = sorted(FOLDER.rglob("operations/*.yml"))
    codes = [yaml.safe_load(path.read_text("utf-8"))["code"] for path in paths]

    assert codes
    assert [code for code in codes if code.count(".") < 2] == []


@pytest.mark.parametrize("code", DEFINITIONS)
def test_the_summary_is_the_first_line_of_the_docstring(code):
    """Checks that an author reads the same explanation of a function in the editor and
    in the API definition.

    ---
    given: the summary in the definition and the docstring in the code.
    expect: the same sentence.
    """
    assert inspect.getdoc(find(code)).splitlines()[0] == DEFINITIONS[code]["summary"]


@pytest.mark.parametrize("code", DEFINITIONS)
def test_only_known_fields_are_used(code):
    """Checks that a mistake in the name of a field is noticed. Otherwise that field
    would be ignored, and nobody would miss it.

    ---
    given: the fields of every definition and its parameters.
    expect: no unknown or misspelled field, and a description for every parameter.
    """
    definition = DEFINITIONS[code]

    assert set(definition) <= KEYS
    for parameter in definition.get("parameters", []):
        assert set(parameter) <= PARAMETER_KEYS
        assert parameter["description"]


@pytest.mark.parametrize("code", DEFINITIONS)
def test_parameters_are_the_same(code):
    """Checks that the API definition describes the function as it really is, including
    the order and the default values.

    ---
    given: the parameters in the definition and in the real function.
    expect: >-
      the same names, types, default values and order; for a list of choices, the same
      values; for this, the same faces.
    """
    found = find(code)
    if not callable(found):
        faces = [
            name
            for name, value in inspect.getmembers_static(type(found))
            if is_face(value)
        ]
        assert faces == sorted(DEFINITIONS[code]["faces"])
        return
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


@pytest.mark.parametrize(
    "name", ["Box", "TaperedBox", "Cylinder", "Cone", "Sphere", "Torus"]
)
def test_the_faces_are_the_same(name):
    """Checks that a face that an author can choose, such as box.top, is known in all
    three places: the definition, the class and the tree.

    ---
    given: the faces in the definition of a shape, in its class and in its node.
    expect: the same names.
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
        or (not callable(found) and code.removeprefix("cbf.") in names)
        or getattr(found.__init__ if inspect.isclass(found) else found, "__code__", 0)
        in called
    }


def is_name(node):
    return isinstance(node, ast.Name)


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.stem)
def test_an_example_names_exactly_the_api_that_it_uses(path):
    """Checks that the header of an example names everything that the example shows, and
    nothing more. It runs the example and looks which functions are called.

    ---
    given: >-
      the api list in the header of an example, and the functions that run when the
      example is loaded.
    expect: the same API definitions.
    """
    docstring = ast.get_docstring(ast.parse(path.read_text("utf-8")))
    header = yaml.safe_load(docstring.partition("---\n")[2])

    assert set(header["api"]) == used_api(path)
