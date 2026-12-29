"""Repeat shapes on a sketch with a pattern of SolidCraft.

---
id: PROBE-PATTERN-03
question: Can we tell which curve on a sketch is a copy of which one?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. The copies come in the order in which the first curves were drawn, again for
  every place, also when we give the curves in another order. A round corner is copied
  too. With more than 20 new curves the answer only counts them, but sketch.inspect
  lists all curves, the new ones last. Copies can be repeated again. The
  pattern command cannot leave out a place. Deleting a copy takes the pattern apart, but
  a copy that becomes a construction line makes no solid and leaves the pattern whole.
  It repeats up to 500 times.
complexity: medium
reason: A list of separate questions, each easy to follow.
---
"""

import solidcraft

EXPECTED = {
    "middle of each copy of the bottom": [[25, 0], [45, 0]],
    "middle of each copy of the right side": [[30, 2], [50, 2]],
    "volume": 887.124,
    "answer for 100 copies": {"curve_count": 99},
    "all 100 in the list, the first one first": True,
    "pattern of a pattern": 6,
    "leave out a place in the command": "refused",
    "patterns after deleting a copy": 0,
    "patterns after making a copy construction": 1,
    "volume without that copy": 188.496,
    "most copies": {500: "done", 501: "refused"},
}


def observe():
    with solidcraft.headless() as design:
        _start(design)
        corners = [[0, 0], [10, 0], [10, 6], [0, 6]]
        names = ["bottom", "right", "top", "left"]
        ends = corners[1:] + corners[:1]
        for name, start, end in zip(names, corners, ends, strict=True):
            _run(design, "sketch.line", points=[start, end], ids=[name])
        corner = _run(design, "sketch.fillet", a="right", b="top", radius=2)
        curves = [*corner["created"]["curves"], *names]
        _repeat(design, curves, 3)
        copies = _curves(design)[len(curves) :]
        _run(design, "sketch.finish")
        design.cmd.solid.extrude(
            profiles="all", distance=5, operation="new", touching="one_body"
        )
        found = {
            "middle of each copy of the bottom": _middles(design, copies[0::5]),
            "middle of each copy of the right side": _middles(design, copies[1::5]),
            "volume": round(design.measure()["bodies"][0]["volume_mm3"], 3),
        }
    return found | _many() | _left_out()


def _start(design):
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    _run(design, "sketch.create", plane={"origin": [0, 0, 0], **axes})


def _run(design, name, **params):
    return design.call_command(id=name, params=params)


def _repeat(design, curves, count):
    way = {"count": count, "spacing": 20, "dir": [1, 0]}
    return _run(design, "sketch.pattern.rectangular", entities=curves, **way)


def _curves(design):
    return [curve["id"] for curve in _run(design, "sketch.inspect")["curves"]]


def _middles(design, curves):
    """Find the upper edge of each wall, and return where its middle is."""
    (body,) = design.measure()["bodies"]
    edges = design.body_topology(body=body["name"])["edges"]
    found = []
    for curve in curves:
        (edge,) = (
            edge
            for edge in edges
            if "F2:top" in edge["name"] and f"F2:side:{curve}" in _faces(edge)
        )
        found.append([round(value) for value in edge["mid"][:2]])
    return found


def _faces(edge):
    return [name.split("#")[0] for name in edge["name"].split("|")]


def _many():
    with solidcraft.headless() as design:
        _start(design)
        circle = {"center": [0, 0], "diameter": 4}
        first = _run(design, "sketch.circle.center", **circle)["created"]["curves"]
        answer = _repeat(design, first, 100)["created"]
        curves = _curves(design)
        listed = curves[:1] == first and len(curves) == 100
    with solidcraft.headless() as design:
        _start(design)
        first = _run(design, "sketch.circle.center", **circle)["created"]["curves"]
        first += _repeat(design, first, 2)["created"]["curves"]
        turn = {"center": [0, 50], "count": 3}
        _run(design, "sketch.pattern.circular", entities=first, **turn)
        nested = len(_curves(design))
    return {
        "answer for 100 copies": {
            key: value for key, value in answer.items() if "curve" in key
        },
        "all 100 in the list, the first one first": listed,
        "pattern of a pattern": nested,
    }


def _left_out():
    """Repeat a circle four times, and try three ways to do without the second copy."""
    with solidcraft.headless() as design:
        _circles(design)
        _run(design, "sketch.delete", entities=[_curves(design)[2]])
        deleted = _patterns(design)
    with solidcraft.headless() as design:
        _circles(design)
        curve = _curves(design)[2]
        _run(design, "sketch.construction", curves=[curve], value=True)
        kept = _patterns(design)
        _run(design, "sketch.finish")
        design.cmd.solid.extrude(
            profiles="all", distance=5, operation="new", touching="one_body"
        )
        volume = round(design.measure()["bodies"][0]["volume_mm3"], 3)
    return {
        "leave out a place in the command": _skip_in_the_command(),
        "patterns after deleting a copy": deleted,
        "patterns after making a copy construction": kept,
        "volume without that copy": volume,
        "most copies": {count: _try(count) for count in (500, 501)},
    }


def _circles(design, **more):
    _start(design)
    circle = {"center": [0, 0], "diameter": 4}
    first = _run(design, "sketch.circle.center", **circle)["created"]["curves"]
    way = {"count": 4, "spacing": 20, "dir": [1, 0]}
    _run(design, "sketch.pattern.rectangular", entities=first, **way, **more)


def _patterns(design):
    """Count the patterns by the dimension that each of them has."""
    found = _run(design, "sketch.inspect")["constraints"]
    return len({one["pattern"] for one in found if "pattern" in one})


def _skip_in_the_command():
    with solidcraft.headless() as design:
        try:
            _circles(design, skip=[2])
        except Exception as problem:
            return "refused" if "unknown key `skip`" in str(problem) else str(problem)
    return "done"


def _try(count):
    with solidcraft.headless() as design:
        _start(design)
        circle = {"center": [0, 0], "diameter": 4}
        first = _run(design, "sketch.circle.center", **circle)["created"]["curves"]
        try:
            _repeat(design, first, count)
        except Exception:
            return "refused"
    return "done"
