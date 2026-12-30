"""Steps that build the model in the chosen CAD programs and measure it.

---
rules: [BUILD-01]
"""

import ast

from batches import results
from behave import step, then, when
from expect import calculate, check, close
from model_steps import model


def _solids(context):
    return {name: made.solids for name, made in results(context).items()}


@then("every backend measures {count:d} {word:w}")
def measure_solids(context, count, word):
    context.measured = _solids(context)
    for name, solids in context.measured.items():
        check(len(solids) == count, count, len(solids), name)


@then("the total volume in every backend is {formula} mm3")
def measure_pieces(context, formula):
    """Leave out the count, because the programs group loose pieces differently."""
    context.measured = _solids(context)
    measure_volume(context, formula)


@then("the volume is {solidcraft} mm3 in SolidCraft and {mitcad} mm3 in MitCAD")
def measure_each_program(context, solidcraft, mitcad):
    """For what the programs make in a different size on purpose."""
    formulas = {"SolidCraft": solidcraft, "MitCad": mitcad}
    for name, solids in _solids(context).items():
        expected = calculate(formulas[name])
        actual = sum(solid.volume for solid in solids)
        check(close(actual, expected), expected, actual, name)


@then("every backend refuses because {reason}")
def refuse_to_build(context, reason):
    for name, result in results(context, may_fail=True).items():
        actual = result.problem or "no refusal"
        check(reason in actual, reason, actual, name)


@then("MitCAD refuses because {reason}")
def mitcad_refuses(context, reason):
    for name, result in results(context, may_fail=True).items():
        if name == "MitCad":
            actual = result.problem or "no refusal"
            check(reason in actual, reason, actual, name)


@then("SolidCraft leaves more than {formula} mm3")
def solidcraft_leaves(context, formula):
    for name, result in results(context, may_fail=True).items():
        if name == "SolidCraft":
            actual = sum(solid.volume for solid in result.solids)
            check(actual > calculate(formula), f"> {formula}", actual, name)


@when("another model {text} was built before in the same session")
def build_before(context, text):
    if hasattr(context, "jobs"):
        context.jobs.append((model(text), False, ""))


@step("it lies between {minimum} and {maximum}")
def measure_bounds(context, minimum, maximum):
    expected = [*ast.literal_eval(minimum), *ast.literal_eval(maximum)]
    for name, (solid,) in context.measured.items():
        actual = [*solid.minimum, *solid.maximum]
        same = all(map(close, actual, expected))
        check(same, expected, actual, name)


@step("together they lie between {minimum} and {maximum}")
def measure_all_bounds(context, minimum, maximum):
    expected = [*ast.literal_eval(minimum), *ast.literal_eval(maximum)]
    for name, solids in context.measured.items():
        low = map(min, zip(*(solid.minimum for solid in solids), strict=True))
        high = map(max, zip(*(solid.maximum for solid in solids), strict=True))
        actual = [*low, *high]
        check(all(map(close, actual, expected)), expected, actual, name)


@step("the total mass is {formula} g")
def measure_mass(context, formula):
    expected = calculate(formula)
    for name, solids in context.measured.items():
        actual = sum(solid.mass or 0 for solid in solids)
        check(close(actual, expected), expected, actual, name)


@step("{count:d} of them have a mass")
def count_masses(context, count):
    for name, solids in context.measured.items():
        actual = sum(solid.mass is not None for solid in solids)
        check(actual == count, count, actual, name)


@step("its volume is {formula} mm3")
@step("the total volume is {formula} mm3")
def measure_volume(context, formula):
    expected = calculate(formula)
    for name, solids in context.measured.items():
        actual = sum(solid.volume for solid in solids)
        check(close(actual, expected), expected, actual, name)
