"""Put the points of a hole on a sketch in SolidCraft, also beside the face.

---
id: PROBE-HOLE-03
question: What does SolidCraft do with a hole when its point is beside the face?
program: solidcraft
version: 0.76.0
conclusion: >-
  It gives only a warning when nothing is hit. Above a groove it drills on, and
  measures the depth from the bottom of that groove. inspect.classify_points tells
  before the hole whether a point is on the body. A hole that goes through does not
  touch what is above the sketch, and a wide one leaves two bodies.
---
"""

import solidcraft

EXPECTED = {
    "on the face": 98.175,
    "beside the face": 0.0,
    "above a groove of 2 deep": 15.708,
    "place on the face": "on",
    "place beside the face": "outside",
    "place above a groove": "outside",
    "through, with a roof above it": 196.35,
    "bodies after a hole that is wider than the plate": 2,
}


def observe():
    return {
        "on the face": _removed([10, 0], depth=5),
        "beside the face": _removed([50, 0], depth=5),
        "above a groove of 2 deep": _removed([0, 0], groove=True, diameter=2, depth=5),
        "place on the face": _place([10, 0, 10]),
        "place beside the face": _place([50, 0, 10]),
        "place above a groove": _place([0, 0, 10], groove=True),
        "through, with a roof above it": _removed([10, 0], roof=True),
        "bodies after a hole that is wider than the plate": _pieces(),
    }


def _box(design, name, corner, size):
    length, width, height = size
    sizes = {"length": length, "width": width, "height": height, "corner": corner}
    design.cmd.solid.box(**sizes, operation="new", body_name=name)


def _plate(design, groove=False, roof=False):
    """Make a plate of 60 x 40 x 10, with a groove in it or a loose plate above it."""
    _box(design, "Plate", [-30, -20, 0], (60, 40, 10))
    if groove:
        _box(design, "Tool", [-2, -25, 8], (4, 50, 4))
        _combine(design, "cut", {})
    if roof:
        _box(design, "Tool", [-30, -20, 20], (60, 40, 10))
        _combine(design, "join", {"touching": "one_body"})


def _combine(design, operation, options):
    design.cmd.solid.combine(
        operation=operation, target="Plate", tools=["Tool"], keep_tools=False, **options
    )


def _drill(design, point, diameter=5, **options):
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    design.cmd.sketch.create(plane={"origin": [0, 0, 10], **axes}, name="Points")
    design.cmd.sketch.point(point=point)
    design.cmd.sketch.finish()
    design.cmd.solid.hole(
        sketch="Points", diameter=diameter, targets=["Plate"], **options
    )


def _removed(point, groove=False, roof=False, **options):
    with solidcraft.headless() as design:
        _plate(design, groove, roof)
        before = design.measure()["total"]["volume_mm3"]
        _drill(design, point, **options)
        return round(before - design.measure()["total"]["volume_mm3"], 3)


def _place(point, groove=False):
    with solidcraft.headless() as design:
        _plate(design, groove)
        answer = design.call_command(
            id="inspect.classify_points", params={"body": "Plate", "points": [point]}
        )
        return answer["results"][0]["class"]


def _pieces():
    with solidcraft.headless() as design:
        _plate(design)
        _drill(design, [0, 0], diameter=50)
        return len(design.measure()["bodies"])
