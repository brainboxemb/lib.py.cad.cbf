"""Steps that build the model in the chosen CAD programs and measure it."""

import ast
import math

from behave import step, then
from expect import check

import cbf
from cbf.backends import BACKENDS
from cbf.forge import Forge

PNG = b"\x89PNG\r\n\x1a\n"


def _backends(context):
    """Return the programs chosen with `-D cad=...`; without one, nothing is proven."""
    names = context.config.userdata.get("cad")
    assert names, (
        "choose a CAD program, for example: check.py library measure --cad all"
    )
    return [BACKENDS[name] for name in names.split(",")]


def _measure(context):
    measured = {}
    for backend in _backends(context):
        with Forge(backend()) as forge:
            forge.build(context.model)
            measured[backend.__name__] = forge.measure()
    return measured


def calculate(formula):
    return eval(formula, {"__builtins__": {}}, {"pi": math.pi})  # noqa: S307


def close(actual, expected):
    return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6)


@then("every backend measures {count:d} {word:w}")
def measure_solids(context, count, word):
    context.measured = _measure(context)
    for name, solids in context.measured.items():
        check(len(solids) == count, count, len(solids), name)


@then("the total volume in every backend is {formula} mm3")
def measure_pieces(context, formula):
    """Leave out the count, because the programs group loose pieces differently."""
    context.measured = _measure(context)
    measure_volume(context, formula)


@then("every backend gives a PNG picture")
def take_picture(context):
    for backend in _backends(context):
        with Forge(backend()) as forge:
            forge.build(context.model)
            start = forge.picture()[:8]
        check(start == PNG, PNG, start, backend.__name__)


@then("every backend refuses because {reason}")
def refuse_to_build(context, reason):
    for backend in _backends(context):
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
