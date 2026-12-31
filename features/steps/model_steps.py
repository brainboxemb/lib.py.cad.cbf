"""Steps that write or load a model, and look at the model tree.

---
architecture: [ARCH-MODEL-01]
complexity: medium
reason: A list of separate steps, each easy to follow.
"""

import contextlib
import tempfile
from pathlib import Path

from behave import given, then, when
from expect import check

import cbf
from cbf.backends import MitCad, SolidCraft
from cbf.backends.plan import Placement
from cbf.forge import Forge
from cbf.forge.loader import load

_MODEL_NAMES = {name: getattr(cbf, name) for name in cbf.__all__}


def model(text, shapes=None):
    names = _MODEL_NAMES | (shapes or {})
    return eval(text, {"__builtins__": {}}, names).node  # noqa: S307


@given("the shapes")
def given_shapes(context):
    """Give names to shapes, one per line, that the models after it can use."""
    context.shapes = getattr(context, "shapes", {})
    for line in context.text.splitlines():
        name, _, shape = line.partition(" = ")
        names = _MODEL_NAMES | context.shapes
        context.shapes[name] = eval(shape, {"__builtins__": {}}, names)  # noqa: S307


@given("the class")
def given_class(context):
    """Run ordinary Python that makes a class, which the models after it can use."""
    context.shapes = getattr(context, "shapes", {})
    names = _MODEL_NAMES | context.shapes
    exec(context.text, names)  # noqa: S102
    context.shapes |= {k: v for k, v in names.items() if k not in _MODEL_NAMES}


def _draw(plane, code, shapes=None):
    """Draw on a plane; every line of the code makes a shape or gives it a name."""
    names = _MODEL_NAMES | (shapes or {})
    with cbf.Sketch(eval(plane, {"__builtins__": {}}, names)) as sketch:  # noqa: S307
        exec(code, {"__builtins__": {}}, names)  # noqa: S102
    return sketch


@given("the sketch on {plane}")
def given_sketch(context, plane):
    """Draw a sketch, which the models after it can use under the name sketch."""
    context.shapes = getattr(context, "shapes", {})
    context.shapes["sketch"] = _draw(plane, context.text, context.shapes)


@given("the sketch {name} on {plane}")
def given_named_sketch(context, name, plane):
    """Draw a sketch under a name of its own, for a model that needs more than one."""
    context.shapes = getattr(context, "shapes", {})
    context.shapes[name] = _draw(plane, context.text, context.shapes)


@given("the model {text}")
def given_model(context, text):
    context.model = model(text, getattr(context, "shapes", None))


@given("a file loaded from {path}")
def given_model_file(context, path):
    context.model = Forge().load_model(path)


def models(context):
    """Return the folder of this scenario. Python removes it with the scenario."""
    if not hasattr(context, "folder"):
        # Collecting the models gives a context without add_cleanup; see batches.py.
        context.folder = tempfile.TemporaryDirectory()
    return Path(context.folder.name, "models")


@given("models as the model path")
def given_model_path(context):
    context.model_path = models(context)
    context.model_path.mkdir()


@given("{first} and {second} as the model path")
def given_model_paths(context, first, second):
    context.model_path = [models(context) / name for name in (first, second)]
    for folder in context.model_path:
        folder.mkdir(parents=True)


@given("a model file {name} with")
def given_file(context, name):
    path = models(context) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(context.text, encoding="utf-8")


@given("I load the model file {name} with")
@when("I load the model file {name} with")
def load_file(context, name):
    given_file(context, name)
    forge = Forge(model_path=getattr(context, "model_path", ()))
    try:
        context.model = forge.load_model(models(context) / name)
        context.refusal = "no refusal"
    except cbf.InvalidModelError as error:
        context.refusal = str(error)
    _check_list(models(context) / name, forge)


def _check_list(path, forge):
    """Check that a list of the files has every file that a run reads."""
    read = set()

    def remember(file):
        read.add(file.resolve())
        return file.read_bytes()

    with contextlib.suppress(cbf.InvalidModelError):
        load(path, forge._model_path, remember)
    listed = forge.list_files(path)
    known = {file.path for file in listed} | {file.project for file in listed}
    check(read <= known, read, known)


@when("I load a file with")
def load_text(context):
    load_file(context, "model.py")


@then('the file is refused with "{message}"')
def refused_file(context, message):
    check(message in context.refusal, message, context.refusal)


@when("I write {text}")
def write_model(context, text):
    try:
        context.model = model(text, getattr(context, "shapes", None))
        context.refusal = None
    except cbf.InvalidModelError as error:
        context.refusal = str(error)


@then("it is the same model as one drawn with {code}")
def same_drawing(context, code):
    expected = _draw("Plane.XY", code).extrude(5).node
    check(context.model == expected, expected, context.model)


@then("it is refused because {name} must be greater than 0")
def refused_size(context, name):
    message = f"{name} must be greater than 0"
    refusal = context.refusal
    check(refusal and refusal.startswith(message), message, refusal)


@then("it is refused because it needs either d or r")
def refused_diameter(context):
    refusal = context.refusal
    check(refusal and "either d or r" in refusal, "either d or r", refusal)


@then('it is refused because "{message}"')
def refused_model(context, message):
    refusal = context.refusal
    check(refusal and message in refusal, message, refusal)


@then("it is the same model as {text}")
def same_model(context, text):
    expected = model(text, getattr(context, "shapes", None))
    check(context.model == expected, expected, context.model)


@then("the component is called {name}")
def is_called(context, name):
    check(context.model.name == name, name, context.model.name)


@then("every design has the components {names}")
def has_components(context, names):
    """Look at the plan, where every component has the name that the program gets."""
    for backend in (SolidCraft(), MitCad()):
        actual = list(dict.fromkeys(_component_names(backend.plan(context.model))))
        check(actual == names.split(", "), names, actual, type(backend).__name__)


def _component_names(part):
    if isinstance(part, Placement):
        yield part.definition.name
        for inside in part.definition.parts:
            yield from _component_names(inside)


@then("the component holds {solids}")
def holds(context, solids):
    names = _MODEL_NAMES | getattr(context, "shapes", {})
    expected = eval(f"({solids},)", {"__builtins__": {}}, names)  # noqa: S307
    expected = tuple(solid.node for solid in expected)
    check(context.model.parts == expected, expected, context.model.parts)


@then("both programs make it like {text}")
def same_commands(context, text):
    """Compare the commands, which also say what the faces of an edge or a hole are."""
    other = model(text, context.shapes)
    for backend in (SolidCraft(), MitCad()):
        expected, actual = backend.translate(other), backend.translate(context.model)
        check(actual == expected, expected, actual, type(backend).__name__)
