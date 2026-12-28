"""Steps that compare a model with what we expect of it."""

import ast
import math
import tempfile
from pathlib import Path

import yaml
from behave import given, step, then, when

import cbf
from cbf.backends import MitCad, SolidCraft
from cbf.forge import Forge

PNG = b"\x89PNG\r\n\x1a\n"
_MODEL_NAMES = {name: getattr(cbf, name) for name in cbf.__all__}


def model(text):
    return eval(text, {"__builtins__": {}}, _MODEL_NAMES).node  # noqa: S307


def calculate(formula):
    return eval(formula, {"__builtins__": {}}, {"pi": math.pi})  # noqa: S307


def close(actual, expected):
    return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6)


def check(correct, expected, actual, where=""):
    prefix = f"{where}: " if where else ""
    assert correct, f"{prefix}expected {expected}, got {actual}"


def solidcraft(context):
    return SolidCraft().translate(context.model)


def mitcad(context):
    return MitCad().translate(context.model)


@given("the model {text}")
def given_model(context, text):
    context.model = model(text)


@given("a file loaded from {path}")
def given_model_file(context, path):
    context.model = Forge().load_model(path)


@when("I load a file with")
def load_text(context):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, "model.py")
        path.write_text(context.text, encoding="utf-8")
        try:
            context.model = Forge().load_model(path)
            context.refusal = "no refusal"
        except cbf.InvalidModelError as error:
            context.refusal = str(error)


@then('the file is refused with "{message}"')
def refused_file(context, message):
    check(message in context.refusal, message, context.refusal)


@when("I write {text}")
def write_model(context, text):
    try:
        context.model = model(text)
        context.refusal = None
    except cbf.InvalidModelError as error:
        context.refusal = str(error)


@then("it is refused because {name} must be greater than 0")
def refused_size(context, name):
    message = f"{name} must be greater than 0"
    refusal = context.refusal
    check(refusal and refusal.startswith(message), message, refusal)


@then("it is refused because it needs either d or r")
def refused_diameter(context):
    refusal = context.refusal
    check(refusal and "either d or r" in refusal, "either d or r", refusal)


@then("it is the same model as {text}")
def same_model(context, text):
    expected = model(text)
    check(context.model == expected, expected, context.model)


@step("SolidCraft receives")
def solidcraft_receives(context):
    expected = [(name, params) for name, params in _lines(context.text)]
    actual = [(item.name, item.params) for item in solidcraft(context)]
    check(actual == expected, expected, actual, "SolidCraft")


@step("MitCAD receives")
def mitcad_receives(context):
    expected = [{"uid": uid, "def": params} for uid, params in _lines(context.text)]
    actual = [item.params for item in mitcad(context)]
    check(actual == expected, expected, actual, "MitCAD")


def _lines(text):
    return yaml.safe_load(text).items()


@step("SolidCraft uses {names}")
def solidcraft_uses(context, names):
    actual = ", ".join(item.name for item in solidcraft(context))
    check(actual == names, names, actual, "SolidCraft")


@step("MitCAD uses {names}")
def mitcad_uses(context, names):
    actual = ", ".join(item.params["def"]["type"] for item in mitcad(context))
    check(actual == names, names, actual, "MitCAD")


@step('the reason for {name} is "{reason}"')
def command_reason(context, name, reason):
    actual = [item.reason for item in solidcraft(context) if item.name == name]
    check(actual == [reason], [reason], actual, "SolidCraft")


@then("every backend measures {count:d} {word:w}")
def measure_solids(context, count, word):
    context.measured = {}
    for backend in context.backends:
        with Forge(backend()) as forge:
            forge.build(context.model)
            solids = forge.measure()
        context.measured[backend.__name__] = solids
        check(len(solids) == count, count, len(solids), backend.__name__)


@then("every backend gives a PNG picture")
def take_picture(context):
    for backend in context.backends:
        with Forge(backend()) as forge:
            forge.build(context.model)
            start = forge.picture()[:8]
        check(start == PNG, PNG, start, backend.__name__)


@then("every backend refuses because {reason}")
def refuse_to_build(context, reason):
    for backend in context.backends:
        with Forge(backend()) as forge:
            try:
                forge.build(context.model)
                actual = "no refusal"
            except cbf.CbfError as error:
                actual = str(error)
        check(reason in actual, reason, actual, backend.__name__)


@step("it lies between {minimum} and {maximum}")
def measure_bounds(context, minimum, maximum):
    expected = [*ast.literal_eval(minimum), *ast.literal_eval(maximum)]
    for name, (solid,) in context.measured.items():
        actual = [*solid.minimum, *solid.maximum]
        same = all(map(close, actual, expected))
        check(same, expected, actual, name)


@step("its volume is {formula} mm3")
@step("the total volume is {formula} mm3")
def measure_volume(context, formula):
    expected = calculate(formula)
    for name, solids in context.measured.items():
        actual = sum(solid.volume for solid in solids)
        check(close(actual, expected), expected, actual, name)
