"""Repeat a cut through everything with a pattern of SolidCraft.

---
id: PROBE-PATTERN-05
question: Can the program repeat a cut through everything, and is every copy right?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes, with features in place of bodies, while the copies stay on the plane of the
  sketch. It can leave out places, and cuts every piece when the solid falls apart. A
  copy that turns off that plane keeps the length of the first cut, so it can stop too
  early. A pattern of only the first pattern misses the copies of the first cut. A copy
  that hits nothing gives only a warning, which counts them.
---
"""

import solidcraft

EXPECTED = {
    "row": [23520.0],
    "one of four left out": [23520.0],
    "a row that splits": [2400.0, 2400.0, 3200.0, 11200.0],
    "turned off the plane": "too short",
    "a pattern of a pattern, where 23040 is right": [23200.0],
    "one copy misses": "1 of 2 cut copies remove no material",
    "all copies miss": "2 of 2 cut copies remove no material",
}


def observe():
    return {
        "row": _repeat(60, 40, 4, _row(3, 10))[0],
        "one of four left out": _repeat(60, 40, 4, {**_row(4, 6), "skip": [3]})[0],
        "a row that splits": _repeat(60, 40, 70, _row(3, 10))[0],
        "turned off the plane": "too short" if _turned() > 23344 else "all",
        "a pattern of a pattern, where 23040 is right": _twice(),
        "one copy misses": _repeat(60, 40, 4, _row(3, 20))[1],
        "all copies miss": _repeat(60, 40, 4, _row(3, 100))[1],
    }


def _row(count, step):
    return {"dir1": [1, 0, 0], "count1": count, "spacing1": step}


def _repeat(length, width, long, row):
    with solidcraft.headless() as design:
        _cut(design, length, width, long)
        result = design.cmd.solid.pattern.rectangular(features=["Cut"], **row)
        return _volumes(design), result.get("warning")


def _turned():
    """Turn a quarter around X, where the solid is 60 mm in place of 10 mm."""
    with solidcraft.headless() as design:
        _cut(design, 40, 60, 4)
        design.cmd.solid.pattern.circular(features=["Cut"], axis="X", count=2, angle=90)
        return sum(_volumes(design))


def _twice():
    with solidcraft.headless() as design:
        _cut(design, 60, 40, 4)
        pattern = design.cmd.solid.pattern.rectangular
        first = pattern(features=["Cut"], **_row(3, 10))["name"]
        pattern(features=[first], dir1=[0, 1, 0], count1=2, spacing1=10)
        return _volumes(design)


def _cut(design, length, width, long):
    """Cut a slot of 4 mm wide through a plate of 10 mm, and join the pieces again."""
    solid, sketch = design.cmd.solid, design.cmd.sketch
    corner = [-length / 2, -width / 2, -5]
    solid.box(length=length, width=width, height=10, corner=corner, body_name="Plate")
    plane = {"origin": [0, 0, 5], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    sketch.create(plane=plane)
    y = long / 2
    sketch.line(points=[[-2, -y], [2, -y], [2, y], [-2, y]], closed=True)
    sketch.finish()
    made = solid.extrude(
        through_all=True,
        direction="negative",
        profiles="all",
        operation="cut",
        targets=["Plate"],
        name="Cut",
    )["created_bodies"]
    if made:
        solid.combine(operation="join", target="Plate", tools=made, touching="one_body")


def _volumes(design):
    return sorted(round(one["volume_mm3"], 3) for one in design.measure()["bodies"])
