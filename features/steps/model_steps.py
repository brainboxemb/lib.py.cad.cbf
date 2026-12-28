"""Steps that write or load a model, and look at the model tree."""

import tempfile
from pathlib import Path

from behave import given, then, when
from expect import check

import cbf
from cbf.forge import Forge

_MODEL_NAMES = {name: getattr(cbf, name) for name in cbf.__all__}


def model(text):
    return eval(text, {"__builtins__": {}}, _MODEL_NAMES).node  # noqa: S307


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


@then('it is refused because "{message}"')
def refused_model(context, message):
    refusal = context.refusal
    check(refusal and message in refusal, message, refusal)


@then("it is the same model as {text}")
def same_model(context, text):
    expected = model(text)
    check(context.model == expected, expected, context.model)
