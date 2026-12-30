"""Let sizes and places follow a parameter in SolidCraft.

---
id: PROBE-PARAMETER-01
question: What can follow a parameter, and what stays where it was?
program: solidcraft
version: 0.77.0
conclusion: >-
  A size, a corner, a move, the factor of a scale and the number of circles on a sketch
  follow. The matrix of a move and the origin of a scale take only numbers. A point on a
  sketch that nothing holds can go along with the others, so it has to be fixed. A half
  is rounded up. Units and functions cannot be a name.
---
"""

from cbf import Parameter, Plane, Sketch, Slot
from cbf.backends import Command, SolidCraft
from cbf.errors import BackendError

NAMES = ("size", "n", "in", "deg", "pi", "min", "clamp", "gt", "d1")
EXPECTED = {
    "length of a box": ([(0.0, 20.0)], [(0.0, 50.0)]),
    "corner of a box": ([(20.0, 30.0)], [(50.0, 60.0)]),
    "move": ([(20.0, 30.0)], [(50.0, 60.0)]),
    "matrix of a move": "refused",
    "origin of a scale": "refused",
    "factor of a scale": ([(0.0, 20.0)], [(0.0, 50.0)]),
    "circles on a sketch": ([(-2.0, 12.0)], [(-2.0, 42.0)]),
    "slot with a plain length, points held": [(-20.0, 20.0)],
    "the same slot, points free": [(-22.814, 22.814)],
    "2.5 rounded": ([(0.0, 3.0)], [(0.0, 6.0)]),
    "refused names": ["in", "deg", "pi", "min", "gt"],
}

wide = Parameter(12)


def observe():
    box = _box([0, 0, 0])
    return {
        "length of a box": _follow([_box([0, 0, 0], length="size")]),
        "corner of a box": _follow([_box(["size", 0, 0])]),
        "move": _follow([box, _on_body("solid.move", translate=["size", 0, 0])]),
        "matrix of a move": _follow([box, _on_body("solid.move", matrix=_matrix())]),
        "origin of a scale": _follow(
            [box, _on_body("solid.scale", factor=2, origin=["size", 0, 0])]
        ),
        "factor of a scale": _follow(
            [box, _on_body("solid.scale", factor="size / (10 mm)", origin=[0, 0, 0])]
        ),
        "circles on a sketch": _follow(_circles()),
        "slot with a plain length, points held": _slot(is_held=True),
        "the same slot, points free": _slot(is_held=False),
        "2.5 rounded": _follow([_box([0, 0, 0], length="round(size / (8 mm)) * 1 mm")]),
        "refused names": [name for name in NAMES if not _takes(name)],
    }


def _box(corner, length=10):
    size = {"length": length, "width": 10, "height": 10}
    params = {**size, "corner": corner, "operation": "new", "body_name": "Body1"}
    return Command("solid.box", params)


def _on_body(name, **params):
    return Command(name, {"bodies": ["Body1"], **params})


def _matrix():
    return [[1, 0, 0, "size"], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def _circles():
    """Draw a row of circles, one for every 10 mm of the size."""
    axes = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    circle = {"center": [0, 0], "diameter": 4}
    way = {"count": "size / (10 mm)", "spacing": 10, "dir": [1, 0]}
    ends = {"distance": 1, "operation": "new", "touching": "one_body"}
    return [
        Command("sketch.create", {"plane": axes}),
        Command("sketch.circle.center", {**circle, "id": "first"}),
        Command("sketch.pattern.rectangular", {"entities": ["first"], **way}),
        Command("sketch.finish", {}),
        Command("solid.extrude", {"profiles": "all", **ends}),
    ]


def _follow(commands):
    """Return where the solids are along x with a size of 20, and then with 50."""
    with SolidCraft() as cad:
        _run(cad, "parameters.add", name="size", expression="20 mm", unit="mm")
        try:
            for command in commands:
                _run(cad, command.name, **command.params)
        except BackendError:
            return "refused"
        before = _along_x(cad)
        _run(cad, "parameters.change", name="size", expression="50 mm")
        return before, _along_x(cad)


def _run(cad, command, **params):
    cad.send([Command(command, params)])


def _along_x(cad):
    return [
        (round(one.minimum[0], 3), round(one.maximum[0], 3)) for one in cad.measure()
    ]


def _slot(is_held):
    """Change the width of a slot, of which the length follows nothing."""
    with Sketch(Plane.XY) as drawing:
        Slot(40, wide)
    with SolidCraft() as cad:
        commands = cad.translate(drawing.extrude(1).node)
        if not is_held:
            commands = [one for one in commands if one.name != "sketch.constraint.fix"]
        cad.send(commands)
        _run(cad, "parameters.change", name="wide", expression="17 mm")
        return _along_x(cad)


def _takes(name):
    with SolidCraft() as cad:
        try:
            _run(cad, "parameters.add", name=name, expression="7 mm", unit="mm")
            _run(cad, "solid.box", **_box([0, 0, 0], length=name).params)
        except BackendError:
            return False
        return _along_x(cad) == [(0, 7)]
