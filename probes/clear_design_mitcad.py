"""Build a model after another one in the same session of MitCAD.

---
id: PROBE-CLEAR-02
question: Is anything of an earlier model left after we start an empty design?
program: mitcad
version: 0.86.0
conclusion: >-
  No. The measurements, the picture and the saved design are the same as in a new
  session, byte for byte.
---
"""

from cbf import Box, Cylinder, Sphere
from cbf.backends import MitCad
from cbf.batch import Job, run

NAME = "design" + MitCad.design_ending
EARLIER = Sphere(d=90) - Box(200, 20, 20)
MODEL = Box(60, 40, 10) - Cylinder(d=8, h=20)
EXPECTED = {"same measurements": True, "same picture": True, "same design": True}


def observe():
    alone = _build(MODEL)
    after = _build(EARLIER, MODEL)
    return {
        "same measurements": after.solids == alone.solids,
        "same picture": after.picture == alone.picture,
        "same design": after.files == alone.files,
    }


def _build(*models):
    """Build the models in one session and return the result of the last one."""
    jobs = [Job(item.node, picture=True, files=frozenset({NAME})) for item in models]
    return run(MitCad(), jobs)[models[-1].node]
