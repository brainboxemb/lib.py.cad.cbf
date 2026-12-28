"""Steps that build the model in the chosen CAD programs and measure it."""

import ast
import json
import math
import os
import shutil
import subprocess
import tempfile
import warnings
from pathlib import Path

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


def _save(context, name):
    """Build, save twice in each program, and return the file of each."""
    folder = Path(tempfile.mkdtemp())
    context.add_cleanup(shutil.rmtree, folder)
    for backend in _backends(context):
        path = folder / backend.__name__ / name.format(ending=backend.design_ending)
        with Forge(backend()) as forge:
            forge.build(context.model)
            forge.save(path)
            forge.save(path)
        yield backend.__name__, path


@then("every backend saves a design of {formula} mm3")
def save_design(context, formula):
    expected = calculate(formula)
    for name, path in _save(context, "design{ending}"):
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
    for name, path in _save(context, "design.step"):
        actual = path.read_text("utf-8").count("MANIFOLD_SOLID_BREP")
        check(actual == count, count, actual, name)


@then("every backend refuses to save {file}")
def refuse_to_save(context, file):
    for backend in _backends(context):
        with Forge(backend()) as forge:
            forge.build(context.model)
            try:
                forge.save(file)
                actual = "no refusal"
            except cbf.NotSupportedError as error:
                actual = str(error)
        check(".step, not" in actual, ".step, not", actual, backend.__name__)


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


def _check_pieces(context, count, names):
    """Count the pieces in the warnings; no warning counts as 0 pieces."""
    context.warnings = []
    for backend in _backends(context):
        if backend.__name__ not in names:
            continue
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            with Forge(backend()) as forge:
                forge.build(context.model)
        actual = [str(item.message) for item in caught]
        text = f"This solid fell apart into {count} separate pieces."
        expected = [text] if count else []
        check(actual == expected, expected, actual, backend.__name__)
        context.warnings.extend(caught)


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
