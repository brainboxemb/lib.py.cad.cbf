"""Build in a session that was already open, and recognize a design that is not new.

---
id: PROBE-OPEN-01
question: >-
  How do we see that a design holds nothing yet, and does a design in inches change the
  sizes?
program: solidcraft
version: 0.76.0
conclusion: >-
  A new design has no path, is not dirty and has nothing to redo. Every other design
  has at least one of these. A design in inches reads our sizes as inches, until the
  design is set to millimeters.
---
"""

import tempfile
from pathlib import Path

import solidcraft

from cbf import Box, Cylinder
from cbf.backends import SolidCraft
from cbf.errors import BackendError
from cbf.forge import Forge

MODEL = (Box(20, 20, 20) - Cylinder(d=8, h=30)).node
CUBE = {"length": 10, "width": 10, "height": 10}
EXPECTED = {
    "new": "built",
    "box": "refused",
    "only a sketch": "refused",
    "only a parameter": "refused",
    "undone": "refused",
    "saved": "refused",
    "volume of a cube of 10 in inches": 16387064.0,
    "volume of a cube of 10 in millimeters": 1000.0,
}


def observe():
    with tempfile.TemporaryDirectory() as folder:
        saved = {"path": str(Path(folder, "empty.sc"))}
        steps = {
            "new": [],
            "box": [("solid.box", CUBE)],
            "only a sketch": [("sketch.create", {"plane": "XY"})],
            "only a parameter": [("parameters.add", {"name": "w", "expression": "5"})],
            "undone": [("solid.box", CUBE), ("edit.undo", {})],
            "saved": [("file.save_as", saved)],
        }
        with solidcraft.headless(allow_paths=[folder]) as session:
            found = {name: _try(session, before) for name, before in steps.items()}
            inches = _cube(session, "in")
            millimeters = _cube(session, "in", "mm")
    return {
        **found,
        "volume of a cube of 10 in inches": inches,
        "volume of a cube of 10 in millimeters": millimeters,
    }


def _cube(session, *units):
    """Set the units one after the other, and measure a cube that is made then."""
    session.call_command(id="file.new", params={})
    for unit in units:
        session.call_command(id="document.units", params={"units": unit})
    session.call_command(id="solid.box", params=CUBE)
    return round(session.measure()["total"]["volume_mm3"], 6)


def _try(session, before):
    """Prepare a design, and tell whether CBF builds in it."""
    session.call_command(id="file.new", params={})
    for name, params in before:
        session.call_command(id=name, params=params)
    try:
        with Forge(SolidCraft(session=session)) as forge:
            forge.build(MODEL)
    except BackendError:
        return "refused"
    return "built"
