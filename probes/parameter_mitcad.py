"""Let sizes and places follow a parameter in MitCAD.

---
id: PROBE-PARAMETER-02
question: What can follow a parameter, and what stays where it was?
program: mitcad
version: 0.98.0
conclusion: >-
  A size, a move, the factor of a scale and a construction plane at a distance follow.
  The origin of a plane, the matrix of a move, the point of a scale and a point on a
  sketch take only numbers; a dimension on the sketch follows. The number of copies
  follows for a pattern of features, and not on a sketch. A half is rounded up. Units
  and functions cannot be a name.
complexity: medium
reason: A list of separate questions, each easy to follow.
---
"""

from cbf.backends import Command, MitCad
from cbf.errors import BackendError

NAMES = ("size", "n", "in", "deg", "pi", "min", "clamp", "gt", "d1")
EXPECTED = {
    "length of a box": ([(0.0, 20.0)], [(0.0, 50.0)]),
    "origin of the plane of a box": "refused",
    "corner of a box": ([(20.0, 30.0)], [(50.0, 60.0)]),
    "a construction plane": ([(20.0, 30.0)], [(50.0, 60.0)]),
    "move": ([(20.0, 30.0)], [(50.0, 60.0)]),
    "matrix of a move": "refused",
    "point of a scale": "refused",
    "factor of a scale": ([(0.0, 20.0)], [(0.0, 50.0)]),
    "point of a sketch": "refused",
    "dimension of a sketch": ([(18.0, 22.0)], [(48.0, 52.0)]),
    "circles repeated on a sketch": "refused",
    "cuts repeated by a feature": (9974.867, 9937.168),
    "2.5 rounded": ([(0.0, 3.0)], [(0.0, 6.0)]),
    "refused names": ["in", "deg", "pi", "min", "clamp"],
}

_UP = {"normal": [0, 0, 1], "x_axis": [1, 0, 0]}


def observe():
    box = _box([0, 0, 0])
    ahead = {"origin": [0, 0, 0], "normal": [1, 0, 0], "x_axis": [0, 1, 0]}
    ahead = {"type": "offset", "plane": ahead, "distance": "size"}
    move = {"type": "translate_xyz", "x": "size", "y": 0, "z": 0}
    return {
        "length of a box": _follow([_box([0, 0, 0], length="size")]),
        "origin of the plane of a box": _follow([_box(["size", 0, 0])]),
        "corner of a box": _follow([_box([0, 0, 0], corner=["size", 0])]),
        "a construction plane": _follow(
            [{"type": "construction_plane", "definition": ahead}, _box("F1")]
        ),
        "move": _follow([box, _on_body("move", transform=move)]),
        "matrix of a move": _follow([box, _on_body("move", transform=_matrix())]),
        "point of a scale": _follow([box, _scale(2, ["size", 0, 0])]),
        "factor of a scale": _follow([box, _scale("size / (10 mm)", [0, 0, 0])]),
        "point of a sketch": _follow(_circle(["size", 0], [])),
        "dimension of a sketch": _follow(_circle([20, 0], [_DISTANCE])),
        "circles repeated on a sketch": _follow(
            _circle([0, 0], []), ["size / (10 mm)", 1]
        ),
        "cuts repeated by a feature": _follow(_cuts(), read=_volume),
        "2.5 rounded": _follow([_box([0, 0, 0], length="round(size / (8 mm)) * 1 mm")]),
        "refused names": [name for name in NAMES if not _takes(name)],
    }


_DISTANCE = {
    "id": "k1",
    "type": "horizontal_distance",
    "a": "p1",
    "b": "p2",
    "signed": True,
    "value": "size",
}


def _box(origin, length=10, corner=(0, 0)):
    plane = origin if isinstance(origin, str) else {"origin": origin, **_UP}
    size = {"length": length, "width": 10, "height": 10, "symmetric": False}
    made = {"operation": "new_body", "participants": []}
    return {"type": "box", "plane": plane, "corner": list(corner), **size, **made}


def _on_body(kind, **more):
    return {"type": kind, "bodies": ["F1.b0"], **more}


def _scale(factor, point):
    size = {"type": "uniform", "factor": factor}
    return _on_body("scale", point={"point": point}, scale=size)


def _matrix():
    rows = [[1, 0, 0, "size"], [0, 1, 0, 0], [0, 0, 1, 0]]
    return {"type": "free", "matrix": rows}


def _circle(center, dimensions):
    """Draw a circle of 4 mm, with a point at the origin to measure from."""
    entities = [
        {"id": "p1", "type": "point", "at": [0, 0], "fixed": True},
        {"id": "p2", "type": "point", "at": center},
        {"id": "c3", "type": "circle", "center": "p2", "radius": 2},
    ]
    axes = {"origin": [0, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
    parts = {"entities": entities, "constraints": [], "dimensions": dimensions}
    return [
        {"type": "sketch", "plane": "xy", "frame": axes, **parts},
        _extrude("new_body"),
    ]


def _extrude(operation, bodies=()):
    extent = {"type": "distance", "distance": 1}
    made = {"operation": operation, "participants": list(bodies)}
    return {
        "type": "extrude",
        "profiles": "all",
        "extent": extent,
        "flip": False,
        **made,
    }


def _cuts():
    """Cut a round pocket of 1 mm deep in a plate, and repeat that for every 10 mm."""
    sketch, _ = _circle([0, 0], [])
    way = {"axis": {"origin": [0, 0, 0], "direction": [1, 0, 0]}, "distance": 10}
    repeat = {
        "type": "rectangular_pattern",
        "distance_type": "spacing",
        "objects": {"type": "features", "features": ["F3"]},
        "direction1": {**way, "quantity": "size / (10 mm)"},
    }
    plate = _box([-5, -5, 0], length=100)
    return [plate, sketch, _extrude("cut", ["F1.b0"]), repeat]


def _along_x(cad):
    return [
        (round(one.minimum[0], 3), round(one.maximum[0], 3)) for one in cad.measure()
    ]


def _volume(cad):
    return round(cad.measure()[0].volume, 3)


def _follow(definitions, count=None, read=_along_x):
    """Return what we read with a size of 20, and then with 50."""
    commands = [
        Command("add_feature", {"uid": f"F{number}", "def": definition})
        for number, definition in enumerate(definitions, 1)
    ]
    if count:
        way = {"direction": [1, 0], "spacing": [10, 10], "count": count}
        params = {"sketch": "F1", "entities": ["c3"], **way}
        commands.insert(1, Command("sketch.rectangular_pattern", params))
    with MitCad() as cad:
        _run(cad, "add_parameter", name="size", value="20 mm", unit="mm")
        try:
            cad.send(commands)
        except BackendError:
            return "refused"
        before = read(cad)
        _run(cad, "set_parameter", name="size", value="50 mm")
        return before, read(cad)


def _run(cad, command, **params):
    cad.design.run(Command(command, params))


def _takes(name):
    with MitCad() as cad:
        try:
            _run(cad, "add_parameter", name=name, value="7 mm", unit="mm")
            _run(cad, "add_feature", uid="F1", **{"def": _box([0, 0, 0], length=name)})
        except BackendError:
            return False
        return _along_x(cad) == [(0, 7)]
