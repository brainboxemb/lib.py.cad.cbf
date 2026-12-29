"""Round edges in MitCAD that a second fillet or a large radius makes difficult.

---
id: PROBE-FILLET-02
question: What does a fillet do with a smooth chain and with a radius that is too large?
program: mitcad
version: 0.98.0
conclusion: >-
  It always follows a smooth chain, and it can list those chains beforehand. An edge
  keeps its name after another fillet. A radius of 50 is refused, but around a whole top
  it can make a wrong solid of a radius that is larger than the plate is thick.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

EXPECTED = {
    "volume after rounding the top": 23959.577,
    "radius that is too large": "refused",
    "edges in the chain at the top": 3,
    "width after rounding the whole top too far": 67.344,
}


def observe():
    return {
        "volume after rounding the top": _round_top_after_corner(radius=1),
        "radius that is too large": _round_top_after_corner(radius=50),
        "edges in the chain at the top": _chain_after_corner(),
        "width after rounding the whole top too far": _round_whole_top(radius=20),
    }


def _round_top_after_corner(radius):
    """Round an upright corner of a plate and then one edge of the top."""
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).node))
        cad.send([_fillet("F2", ["E{F1:side1|F1:side2}"], 3)])
        try:
            cad.send([_fillet("F3", ["E{F1:side1|F1:top}"], radius)])
        except BackendError:
            return "refused"
        return round(cad.measure()[0].volume, 3)


def _round_whole_top(radius):
    """Round the whole top of a plate that is 60 wide, and return its new width."""
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).node))
        edges = [f"E{{F1:side{side}|F1:top}}" for side in range(4)]
        cad.send([_fillet("F2", edges, radius)])
        solid = cad.measure()[0]
        return round(solid.maximum[0] - solid.minimum[0], 3)


def _chain_after_corner():
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).node))
        cad.send([_fillet("F2", ["E{F1:side1|F1:side2}"], 3)])
        chains = cad.design.query("tangent_chains", body="F1.b0")["chains"]
        return next(len(chain) for chain in chains if "E{F1:side1|F1:top}" in chain)


def _fillet(uid, edges, radius):
    definition = {"type": "fillet", "body": "F1.b0", "edges": edges, "radius": radius}
    return Command("add_feature", {"uid": uid, "def": definition})
