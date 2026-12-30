"""Give a component with another one in it a color and a material.

---
id: PROBE-MATERIAL-02
question: What gets the color and the material of a component, and which names are free?
program: mitcad
version: 0.98.0
conclusion: >-
  A component has a material, and one in it does not get that. A color goes to one body.
  A name can be used once, also one of MitCAD itself, for a material and for a color.
  PETG and petg are two names. A STEP file does not have the colors.
---
"""

import os
import re

from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError

EXPECTED = {
    "components with the material": ["C2"],
    "bodies with the color": ["F1.b0"],
    "colors in a STEP file with a red body": ["0.8, 0.8, 0.8"],
    "the name PETG again": "refused",
    "the name petg after PETG": "accepted",
    "the name Steel": "refused",
    "the same color again": "refused",
    "its own materials": {
        "Steel": 7.85,
        "Stainless Steel": 8.0,
        "Cast Iron": 7.2,
        "Aluminum": 2.7,
        "Copper": 8.96,
        "Brass": 8.5,
        "Titanium": 4.43,
        "ABS Plastic": 1.06,
        "Nylon": 1.14,
        "PLA Plastic": 1.24,
        "Polycarbonate": 1.2,
        "Glass": 2.5,
    },
}


def observe():
    connection = Connection(os.environ.get("CBF_MITCAD_CLI", "mitcad-cli"))
    document = connection.tool("document_create")["document"]

    def run(command, **params):
        given = {"document": document, "command": {"cmd": command, **params}}
        return connection.tool("model_command", **given)["result"]

    def ask(query):
        given = {"document": document, "query": {"query": query}}
        return connection.tool("model_query", **given)["result"]

    def attempt(command, **params):
        try:
            run(command, **params)
        except BackendError:
            return "refused"
        return "accepted"

    try:
        _make(run)
        red = {"name": "#ff0000", "base_color": [1, 0, 0]}
        petg = run("create_material", name="PETG", density=1.27)["id"]
        color = run("create_appearance", **red)["id"]
        run("set_component_material", component="C2", material=petg)
        run("set_body_appearance", uid="F1.b0", appearance=color)
        (used,) = [one for one in ask("materials") if one["id"] == petg]
        return {
            "components with the material": used["components"],
            "bodies with the color": [
                body["uid"] for body in ask("bodies") if body.get("appearance")
            ],
            "colors in a STEP file with a red body": _step(connection, document),
            "the name PETG again": attempt("create_material", name="PETG", density=2),
            "the name petg after PETG": attempt(
                "create_material", name="petg", density=2
            ),
            "the name Steel": attempt("create_material", name="Steel", density=2),
            "the same color again": attempt("create_appearance", **red),
            "its own materials": _known(ask("materials")),
        }
    finally:
        connection.close()


def _step(connection, document):
    path = {"path": "probe.step", "format": "step", "overwrite": True}
    connection.tool("model_export", document=document, **path)
    text = (connection.workspace / "probe.step").read_text("utf-8")
    colors = set(re.findall(r"COLOUR_RGB\([^,]*,([^)]*)", text))
    return [
        ", ".join(f"{float(part):.1f}" for part in color.split(","))
        for color in sorted(colors)
    ]


def _known(materials):
    found = {one["name"]: one["density"] for one in materials if one["built_in"]}
    return {name: found.get(name) for name in EXPECTED["its own materials"]}


def _make(run):
    """Make a component C2, and in it C3; each has a body."""
    run("activate_component", component="C0")
    for uid, name in (("F1", "Part"), ("F2", "Inner")):
        run("create_component", name=name)
        sizes = {"length": 10, "width": 10, "height": 10}
        box = {"type": "box", "plane": "xy", "corner": [0, 0], **sizes}
        new = {"operation": "new_body", "participants": []}
        run("add_feature", uid=uid, **{"def": {**box, **new}})
