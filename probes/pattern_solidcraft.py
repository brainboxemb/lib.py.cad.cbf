"""Repeat bodies with a pattern of SolidCraft, and cut with all of them at once.

---
id: PROBE-PATTERN-01
question: Can one cut use a pattern of bodies, with names that we can read?
program: solidcraft
version: 0.75.0
conclusion: >-
  Yes. One cut with the first body and all copies is right, also when it splits the
  solid or when a copy misses. A copy keeps the name of the face, with the pattern and
  a number behind it. A pattern of a pattern adds one more. In a grid the second
  direction counts first. Copies can be left out by that number, but not the first
  body. A copy that is left out still uses one of the names that we give.
complexity: medium
reason: A list of separate questions, each easy to follow.
---
"""

import math

import solidcraft

HOLE = math.pi * 4**2 * 10
EXPECTED = {
    "row": [round(100 * 40 * 10 - 4 * HOLE, 3)],
    "faces of the row": [
        "F2:side",
        "F2:side@F3.1",
        "F2:side@F3.2",
        "F2:side@F3.3",
    ],
    "row that splits": [1600.0, 1600.0, 2800.0, 2800.0],
    "copy that misses": [round(60 * 40 * 10 - 3 * HOLE, 3)],
    "ring, then a row of it": 12,
    "faces of the last copy": ["F1:bottom@F2.5@F3.1", "F1:side@F2.5@F3.1"],
    "first copy in a grid": "second direction",
    "two places left out of six": [[0, 0], [0, 40], [30, 0], [60, 40]],
    "leave out the first": "refused",
    "names without the first copy of two bodies": ["N2", "N4"],
}


def observe():
    row, faces = _cut(100, 40, _hole(-30), count1=4)
    copies, last = _ring_and_row()
    return {
        "row": row,
        "faces of the row": [name for name in faces if name.startswith("F2")],
        "row that splits": _cut(100, 10, _slot, count1=3)[0],
        "copy that misses": _cut(60, 40, _hole(-20), count1=4)[0],
        "ring, then a row of it": copies,
        "faces of the last copy": last[:2],
        "first copy in a grid": _first_in_grid(),
        "two places left out of six": _left_out([4, 5]),
        "leave out the first": _leave_out_the_first(),
        "names without the first copy of two bodies": _names_left(),
    }


def _hole(x):
    return lambda solid: _cylinder(solid, x)


def _slot(solid):
    _box(solid, "Tool", 4, 20, 20, x=-20)


def _cut(length, width, make_tool, count1):
    """Cut a plate with a tool and its copies, 20 mm apart along x."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _box(solid, "Plate", length, width, 10)
        make_tool(solid)
        copies = solid.pattern.rectangular(
            bodies=["Tool"], dir1=[1, 0, 0], count1=count1, spacing1=20
        )["created_bodies"]
        tools = ["Tool", *copies]
        solid.combine(operation="cut", target="Plate", tools=tools, keep_tools=False)
        volumes = sorted(
            round(body["volume_mm3"], 3) for body in design.measure()["bodies"]
        )
        return volumes, _faces(design, "Plate")


def _ring_and_row():
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _cylinder(solid, 35)
        ring = solid.pattern.circular(bodies=["Tool"], axis="Z", count=6)
        bodies = ["Tool", *ring["created_bodies"]]
        row = solid.pattern.rectangular(
            bodies=bodies, dir1=[0, 0, 1], count1=2, spacing1=30
        )
        count = len(design.measure()["bodies"])
        return count, _faces(design, row["created_bodies"][-1])


def _first_in_grid():
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _cylinder(solid, 0)
        first, *_ = solid.pattern.rectangular(
            bodies=["Tool"],
            dir1=[1, 0, 0],
            count1=2,
            spacing1=30,
            dir2=[0, 1, 0],
            count2=2,
            spacing2=40,
        )["created_bodies"]
        edges = design.body_topology(body=first)["edges"]
        return "second direction" if edges[0]["mid"][1] > 20 else "first direction"


def _left_out(skip):
    """Leave out places of a grid of three by two; the first one has number 1."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _cylinder(solid, 0)
        copies = solid.pattern.rectangular(
            bodies=["Tool"],
            dir1=[1, 0, 0],
            count1=3,
            spacing1=30,
            dir2=[0, 1, 0],
            count2=2,
            spacing2=40,
            skip=skip,
        )["created_bodies"]
        faces = [design.body_topology(body=body)["faces"] for body in ("Tool", *copies)]
    sides = [face["cylinder"] for one in faces for face in one if "cylinder" in face]
    return sorted([round(side["origin"][axis]) for axis in (0, 1)] for side in sides)


def _leave_out_the_first():
    try:
        _left_out([1])
    except Exception:
        return "refused"
    return "done"


def _names_left():
    """Repeat two bodies twice, with four names, and leave out the first copy."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _box(solid, "One", 2, 2, 2, x=0)
        _box(solid, "Two", 2, 2, 2, x=5)
        return solid.pattern.rectangular(
            bodies=["One", "Two"],
            dir1=[0, 1, 0],
            count1=3,
            spacing1=10,
            skip=[2],
            body_names=["N1", "N2", "N3", "N4"],
        )["created_bodies"]


def _faces(design, body):
    return sorted(face["name"] for face in design.body_topology(body=body)["faces"])


def _cylinder(solid, x):
    solid.cylinder(
        diameter=8, height=20, base=[x, 0, -10], operation="new", body_name="Tool"
    )


def _box(solid, name, length, width, height, x=0):
    solid.box(
        length=length,
        width=width,
        height=height,
        corner=[x - length / 2, -width / 2, -height / 2],
        operation="new",
        body_name=name,
    )
