"""Hollow several solids in SolidCraft.

---
id: PROBE-SHELL-03
question: What can SolidCraft make hollow, and what if a wall does not fit?
program: solidcraft
version: 0.77.0
conclusion: >-
  One command does it, with one, several or no faces open, and also with walls to the
  outside. A hole gets a wall around it. With all sides open two bodies are left. A wall
  that leaves no room is refused, also when only a part of the solid has no room. A
  fillet that would break through the wall is refused. A chamfer of the upright edges is
  not: it cuts slits in the corners.
---
"""

import math

import solidcraft

EXPECTED = {
    "top open": [27152.0],
    "closed": [36784.0],
    "top and front open": [22336.0],
    "all sides open": [10800.0, 10800.0],
    "top open, walls outside": [30512.0],
    "with a hole": [round(27152 + math.pi * (49 * 28 - 25 * 30), 3)],
    "wall as thick as half the width": "refused",
    "a narrow part without room": "refused",
    "fillet of 8 around the bottom": "refused",
    "chamfer of 5 at the upright edges": [round(27152 - 4 * 12.5 * 30 + 4 * 14, 3)],
}
SIDES = ["F1:+x", "F1:-x", "F1:+y", "F1:-y"]


def observe():
    return {
        "top open": _hollow(["F1:+z"]),
        "closed": _hollow([]),
        "top and front open": _hollow(["F1:+z", "F1:-y"]),
        "all sides open": _hollow(SIDES),
        "top open, walls outside": _hollow(["F1:+z"], direction="outside"),
        "with a hole": _hollow(["F1:+z"], before=_drill),
        "wall as thick as half the width": _hollow(["F1:+z"], thickness=30),
        "a narrow part without room": _hollow([], thickness=4, before=_add_neck),
        "fillet of 8 around the bottom": _hollow(
            ["F1:+z"], after=lambda design: _finish(design, "fillet", "F1:-z", radius=8)
        ),
        "chamfer of 5 at the upright edges": _hollow(["F1:+z"], after=_cut_upright),
    }


def _hollow(faces, thickness=2, before=None, after=None, **options):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        size = {"length": 90, "width": 60, "height": 30}
        solid.box(**size, corner=[-45, -30, -15], body_name="Case")
        try:
            if before:
                before(design)
            solid.shell(body="Case", faces=faces, thickness=thickness, **options)
            if after:
                after(design)
        except Exception:
            return "refused"
        bodies = design.measure()["bodies"]
        return [round(body["volume_mm3"], 3) for body in bodies]


def _drill(design):
    design.cmd.solid.hole(position=[0, 0, 15], diameter=10, targets=["Case"])


def _add_neck(design):
    """Join a second block with a bar of 6 x 6, too narrow for two walls of 4."""
    options = {"operation": "join", "targets": ["Case"]}
    size = {"length": 40, "width": 6, "height": 6}
    design.cmd.solid.box(**size, corner=[45, -3, -3], **options)
    size = {"length": 30, "width": 30, "height": 30}
    design.cmd.solid.box(**size, corner=[80, -15, -15], **options)


def _cut_upright(design):
    pairs = {frozenset({x, y}) for x in SIDES[:2] for y in SIDES[2:]}
    edges = design.body_topology(body="Case")["edges"]
    picks = [
        {"body": "Case", "index": edge["index"]}
        for edge in edges
        if frozenset(edge["name"].split("|")) in pairs
    ]
    design.cmd.solid.chamfer(edges=picks, distance=5)


def _finish(design, operation, face, **size):
    edges = design.body_topology(body="Case")["edges"]
    picks = [
        {"body": "Case", "index": edge["index"]}
        for edge in edges
        if face in edge["name"].split("|")
    ]
    getattr(design.cmd.solid, operation)(edges=picks, **size)
