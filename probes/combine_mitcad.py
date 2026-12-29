"""Join and intersect shapes that are apart in MitCAD.

---
id: PROBE-COMBINE-02
question: How many bodies does a combine give, and how does it read several tools?
program: mitcad
version: 0.98.0
conclusion: >-
  A join with one_body always gives one body. An intersection keeps what the target
  shares with any of the tools, not with all of them. Pieces of an intersection stay
  one body, where SolidCraft makes two.
---
"""

from cbf.backends import Command, MitCad

EXPECTED = {
    "join apart": [2000.0],
    "join apart without one_body": [1000.0, 1000.0],
    "intersect with two tools": [800.0],
    "intersect with two tools apart": [500.0],
}


def observe():
    return {
        "join apart": _volumes((50, 0), operation="join", one_body=True),
        "join apart without one_body": _volumes((50, 0), operation="join"),
        "intersect with two tools": _volumes((5, 0), (2, 0), operation="intersect"),
        "intersect with two tools apart": _volumes(
            (7.5, 0), (-7.5, 0), operation="intersect"
        ),
    }


def _volumes(*places, **options):
    """Combine a cube of 10 mm with equal cubes at other places."""
    cubes = [_cube(f"F{n}", place) for n, place in enumerate([(0, 0), *places], 1)]
    combine = {
        "type": "combine",
        "target": "F1.b0",
        "tools": [f"{cube.params['uid']}.b0" for cube in cubes[1:]],
        "keep_tools": False,
        "new_component": False,
        **options,
    }
    with MitCad() as cad:
        cad.send([*cubes, Command("add_feature", {"uid": "F9", "def": combine})])
        return [round(solid.volume, 6) for solid in cad.measure()]


def _cube(uid, place):
    definition = {
        "type": "box",
        "plane": "xy",
        "corner": list(place),
        "length": 10,
        "width": 10,
        "height": 10,
        "symmetric": False,
        "operation": "new_body",
        "participants": [],
    }
    return Command("add_feature", {"uid": uid, "def": definition})
