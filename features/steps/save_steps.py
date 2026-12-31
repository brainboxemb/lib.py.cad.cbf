"""Steps that save a design or a picture, and read it again.

---
rules: [BUILD-02, SAVE-01]
"""

import json
import os
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

from batches import results
from behave import then
from expect import calculate, check, close
from pictures import colors_on

PNG = b"\x89PNG\r\n\x1a\n"


@then("every backend gives a PNG picture")
def take_picture(context):
    for name, result in results(context, picture=True).items():
        start = result.picture[:8]
        check(start == PNG, PNG, start, name)


@then("every picture shows no colors")
@then("every picture shows the colors {colors}")
def show_colors(context, colors=""):
    """Light and shadow change how bright a color is, so compare the kind of color."""
    for name, result in results(context, picture=True).items():
        seen = colors_on(result.picture)
        check(seen == set(filter(None, colors.split(", "))), colors, seen, name)


@then("every backend saves a design of {formula} mm3")
def save_design(context, formula):
    expected = calculate(formula)
    for name, result in results(context, file="design{ending}").items():
        file = next(name for name in result.files if not name.endswith(".step"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, file)
            path.write_bytes(result.files[file])
            actual = READERS[name](path)
        check(close(actual, expected), expected, actual, name)


def _volume_in_solidcraft(path):
    import solidcraft

    with solidcraft.headless(design=str(path)) as design:
        return design.measure()["total"]["volume_mm3"]


def _volume_in_mitcad(path):
    return sum(body["volume"] for body in _info_of_mitcad(path)["report"]["bodies"])


def _info_of_mitcad(path):
    program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
    command = [program, "info", str(path), "--json", "--properties"]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


READERS = {"SolidCraft": _volume_in_solidcraft, "MitCad": _volume_in_mitcad}


@then("every backend saves a STEP file with {count:d} solids")
def save_step(context, count):
    for name, result in results(context, file="design.step").items():
        actual = result.files["design.step"].count(b"MANIFOLD_SOLID_BREP")
        check(actual == count, count, actual, name)


@then("every backend saves a design with the parts {names}")
def save_parts(context, names):
    expected = set(names.split(", "))
    for name, result in results(context, file="design{ending}").items():
        file = next(name for name in result.files if not name.endswith(".step"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, file)
            path.write_bytes(result.files[file])
            saved = NAMES[name](path)
        check(expected <= saved, expected, saved, name)
        others = {one for one in saved - expected if "=" in one}
        check(not others, "no other part with a size", others, name)


def _parts_in_solidcraft(path):
    """A design is a zip file, and document.json in it has the components."""
    with zipfile.ZipFile(path) as design:
        document = json.loads(design.read("document.json"))
    return {component["name"] for component in document["components"]}


def _parts_in_mitcad(path):
    """The places of a part are in the answer too, as in Pin:1 and Pin:2."""
    names = _names(_info_of_mitcad(path))
    return {re.sub(r":\d+$", "", name) for name in names}


def _names(value):
    """Find every name in an answer, however deep it is."""
    if isinstance(value, dict):
        if isinstance(value.get("name"), str):
            yield value["name"]
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            yield from _names(item)


NAMES = {"SolidCraft": _parts_in_solidcraft, "MitCad": _parts_in_mitcad}
