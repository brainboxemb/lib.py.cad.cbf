"""Build a model after another one in the same session of SolidCraft.

---
id: PROBE-CLEAR-01
question: Is anything of an earlier model left after we start an empty design?
program: solidcraft
version: 0.77.0
conclusion: >-
  No. The measurements, the picture and the saved design are the same as in a new
  session, byte for byte.
---
"""

import tempfile
from pathlib import Path

from cbf import Box, Cylinder, Sphere
from cbf.backends import SolidCraft
from cbf.forge import Forge

NAME = "design" + SolidCraft.design_ending
EARLIER = Sphere(d=90) - Box(200, 20, 20)
MODEL = Box(60, 40, 10) - Cylinder(d=8, h=20)
EXPECTED = {"same measurements": True, "same picture": True, "same design": True}


def observe():
    alone = _build(MODEL)
    after = _build(EARLIER, MODEL)
    names = ("same measurements", "same picture", "same design")
    return {
        name: one == other for name, one, other in zip(names, alone, after, strict=True)
    }


def _build(*models):
    """Build the models in one session and return what the last one gives."""
    with Forge(SolidCraft()) as forge, tempfile.TemporaryDirectory() as folder:
        for model in models:
            forge.build(model.node)
        path = Path(folder, NAME)
        forge.save(path)
        return forge.measure(), forge.picture(), path.read_bytes()
