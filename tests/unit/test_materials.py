"""The list of materials is the same as in the API definition and in both programs.

---
architecture: [ARCH-MATERIAL-01]
"""

import ast
from pathlib import Path

import pytest
import yaml

from cbf import Materials

ROOT = Path(__file__).parents[2]
LIST = {one.value.node.name: one.value.node.density for one in Materials}


def noted(probe):
    """Read what a probe noted, without the CAD program that it needs."""
    tree = ast.parse((ROOT / "probes" / probe).read_text("utf-8"))
    (value,) = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign) and node.targets[0].id == "EXPECTED"
    ]
    return ast.literal_eval(value)["its own materials"]


@pytest.mark.parametrize("program", ["solidcraft", "mitcad"])
def test_the_programs_have_the_same_materials(program):
    """Checks that a material in the list has the name and the density that the program
    itself uses. Otherwise CBF would make a second Steel beside the one of the program.

    ---
    given: the materials that the probe found, where MitCAD calls PLA PLA Plastic.
    expect: every material in the list, with the same density.
    """
    found = noted(f"material_{program}.py")
    found = {name.replace("PLA Plastic", "PLA"): found[name] for name in found}

    assert found == LIST


def test_the_api_definition_gives_the_densities():
    """Checks that an author reads the right densities in the API definition.

    ---
    given: the sentence with all densities in the definition of Materials.
    expect: each material with the density that the model gets.
    """
    path = ROOT / "api" / "component" / "materials.yml"
    text = yaml.safe_load(path.read_text("utf-8"))["limits"][0]
    written = text.removesuffix(".").partition(": ")[2]

    assert written == ", ".join(
        f"{one.name} {one.value.node.density:g}" for one in Materials
    )
