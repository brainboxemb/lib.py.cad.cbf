"""Repeat steps on the timeline of SolidCraft: a cut or a join, also with its finish.

---
id: PROBE-PATTERN-07
question: Which steps can a pattern repeat, and does the number of copies follow?
program: solidcraft
version: 0.77.0
conclusion: >-
  A cut and a join of an extrude, a revolve or a separate body, also together with a
  chamfer or a fillet. The count can follow a parameter, more and fewer and back again.
  A pattern of a pattern is right when the first step is repeated along. A copied face
  is named after the step, as in F2:side@F3.1. But the copies of a combine with more
  tools only get numbers, as in F7:face:10, and a pattern of a pattern counts on after
  the number of places.
---
"""

import math

import solidcraft

PLATE = 200 * 40 * 10
HOLE = math.pi * 4**2 * 6
CONE = math.pi * 4**2 * (5 + 3 / 3)
RIM = math.pi * (61 / 3 - 16)
COUNTS = (3, 5, 2, 3)

EXPECTED = {
    "extrude, cut": [round(PLATE - n * HOLE, 2) for n in COUNTS],
    "extrude, join": [round(PLATE + n * HOLE, 2) for n in COUNTS],
    "revolve, cut": [round(PLATE - n * CONE, 2) for n in COUNTS],
    "revolve, join": [round(PLATE + n * CONE, 2) for n in COUNTS],
    "combine, cut": [round(PLATE - n * HOLE, 2) for n in COUNTS],
    "combine, join": [round(PLATE + n * HOLE, 2) for n in COUNTS],
    "cut and chamfer": [round(PLATE - n * (HOLE + RIM), 2) for n in COUNTS],
    "pattern of a pattern": [round(PLATE - 2 * n * HOLE, 2) for n in COUNTS],
    "faces of a cut": ["F3:side:c1", "F3:side:c1@F4.1", "F3:side:c1@F4.2"],
    "copied faces of two tools": ["F7:face:10", "F7:face:11"],
}


def observe():
    return {
        "extrude, cut": _counts(_extrude("cut")),
        "extrude, join": _counts(_extrude("join")),
        "revolve, cut": _counts(_revolve("cut")),
        "revolve, join": _counts(_revolve("join")),
        "combine, cut": _counts(_combine("cut")),
        "combine, join": _counts(_combine("join")),
        "cut and chamfer": _counts(_cut_and_chamfer),
        "pattern of a pattern": _counts(_twice),
        "faces of a cut": _faces(_extrude("cut")),
        "copied faces of two tools": _faces(_combine("cut", 4, 2))[1:3],
    }


def _counts(steps):
    """Repeat steps, and measure after every change of the count."""
    with solidcraft.headless() as design:
        _repeat(design, steps)
        found = []
        for count in COUNTS:
            design.cmd.parameters.change(name="n", expression=str(count))
            found.append(round(design.measure()["total"]["volume_mm3"], 2))
        return found


def _faces(steps):
    with solidcraft.headless() as design:
        _repeat(design, steps)
        faces = design.body_topology(body="Plate")["faces"]
        names = [face["name"] for face in faces]
        kinds = (":side", ":face:")
        return sorted(name for name in names if any(kind in name for kind in kinds))


def _repeat(design, steps):
    cmd = design.cmd
    cmd.parameters.add(name="n", expression=str(COUNTS[0]), unit="")
    corner = [-100, -20, -10]
    cmd.solid.box(length=200, width=40, height=10, corner=corner, body_name="Plate")
    row = {"dir1": [1, 0, 0], "count1": "n", "spacing1": 30}
    cmd.solid.pattern.rectangular(features=steps(cmd), **row)


def _circle(cmd, z=0, radius=4):
    plane = {"origin": [-80, 0, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    cmd.sketch.create(plane=plane)
    cmd.sketch.circle.center(center=[0, 0], diameter=2 * radius)
    cmd.sketch.finish()


def _step(operation, name="Step"):
    where = {"operation": operation, "targets": ["Plate"], "name": name}
    return {"profiles": "all", **where}


def _extrude(operation):
    def steps(cmd):
        _circle(cmd)
        far = -6 if operation == "cut" else 6
        cmd.solid.extrude(distance=far, **_step(operation))
        return ["Step"]

    return steps


def _revolve(operation):
    def steps(cmd):
        down = -1 if operation == "cut" else 1
        plane = {"origin": [-80, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
        cmd.sketch.create(plane=plane)
        half = [[0, -down], [4, -down], [4, 5 * down], [0, 8 * down]]
        cmd.sketch.line(points=half, closed=True)
        cmd.sketch.finish()
        cmd.solid.revolve(axis="y", **_step(operation))
        return ["Step"]

    return steps


def _combine(operation, *radii):
    def steps(cmd):
        for number, radius in enumerate(radii or (4,)):
            _circle(cmd, -6 if operation == "cut" else -1, radius)
            new = {"operation": "new", "body_name": f"Tool{number}"}
            cmd.solid.extrude(distance=7, profiles="all", **new)
        tools = [f"Tool{number}" for number in range(len(radii or (4,)))]
        how = {"operation": operation, "target": "Plate", "name": "Step"}
        cmd.solid.combine(tools=tools, keep_tools=False, **how)
        return ["Step"]

    return steps


def _cut_and_chamfer(cmd):
    first = _extrude("cut")(cmd)
    cmd.solid.chamfer(edges=[[-76, 0, 0]], distance=1, name="Rim")
    return [*first, "Rim"]


def _twice(cmd):
    first = _extrude("cut")(cmd)
    row = {"dir1": [0, 1, 0], "count1": 2, "spacing1": 10}
    cmd.solid.pattern.rectangular(features=first, name="Row", **row)
    return [*first, "Row"]
