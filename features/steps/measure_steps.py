"""Steps that build the model in the chosen CAD programs and measure it."""

import ast
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

from batches import results
from behave import step, then, when
from expect import check
from model_steps import model

PNG = b"\x89PNG\r\n\x1a\n"


def _solids(context):
    return {name: made.solids for name, made in results(context).items()}


def calculate(formula):
    return eval(formula, {"__builtins__": {}}, {"pi": math.pi})  # noqa: S307


def close(actual, expected):
    return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6)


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


@then("every backend gives a PNG picture")
def take_picture(context):
    for name, result in results(context, picture=True).items():
        start = result.picture[:8]
        check(start == PNG, PNG, start, name)


@then("every backend saves a design of {formula} mm3")
def save_design(context, formula):
    expected = calculate(formula)
    for name, result in results(context, file="design{ending}").items():
        file = next(name for name in result.files if not name.endswith(".step"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, file)
            path.write_bytes(result.files[file])
            actual = _READERS[name](path)
        check(close(actual, expected), expected, actual, name)


def _volume_in_solidcraft(path):
    import solidcraft

    with solidcraft.headless(design=str(path)) as design:
        return design.measure()["total"]["volume_mm3"]


def _volume_in_mitcad(path):
    program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
    command = [program, "info", str(path), "--json", "--properties"]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return sum(body["volume"] for body in json.loads(result.stdout)["report"]["bodies"])


_READERS = {"SolidCraft": _volume_in_solidcraft, "MitCad": _volume_in_mitcad}


@then("every backend saves a STEP file with {count:d} solids")
def save_step(context, count):
    for name, result in results(context, file="design.step").items():
        actual = result.files["design.step"].count(b"MANIFOLD_SOLID_BREP")
        check(actual == count, count, actual, name)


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


@step("its volume is {formula} mm3")
@step("the total volume is {formula} mm3")
def measure_volume(context, formula):
    expected = calculate(formula)
    for name, solids in context.measured.items():
        actual = sum(solid.volume for solid in solids)
        check(close(actual, expected), expected, actual, name)


def _check_pieces(context, count, names):
    """Count the pieces in the warnings; no warning counts as 0 pieces."""
    context.warnings = []
    for name, result in results(context).items():
        if name not in names:
            continue
        actual = [str(item.message) for item in result.warnings]
        text = f"This solid fell apart into {count} separate pieces."
        expected = [text] if count else []
        check(actual == expected, expected, actual, name)
        context.warnings.extend(result.warnings)


@then("every backend warns about {count:d} pieces")
def warn_everywhere(context, count):
    _check_pieces(context, count, {"SolidCraft", "MitCad"})


@then("SolidCraft warns about {count:d} pieces")
def warn_in_solidcraft(context, count):
    _check_pieces(context, count, {"SolidCraft"})


@then("MitCAD warns about {count:d} pieces")
def warn_in_mitcad(context, count):
    _check_pieces(context, count, {"MitCad"})


@then("the warning names line {line:d} of {file}")
def warning_line(context, line, file):
    for item in context.warnings:
        actual = (Path(item.filename).name, item.lineno)
        check(actual == (file, line), (file, line), actual)
