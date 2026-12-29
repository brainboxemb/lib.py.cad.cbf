"""Mirror bodies in SolidCraft, and use the mirror image.

---
id: PROBE-MIRROR-01
question: Does a mirror give a second body, about any plane, with readable names?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes, about an origin plane or any plane with a point and a direction. The image is a
  body of its own, also when it overlaps the first one, and it stays when the first
  one is removed. A face of it keeps its name,
  with the mirror behind it, as in F1:+z@F2.1, the same as in a pattern.
---
"""

import solidcraft

EXPECTED = {
    "about YZ": [[-15, 0, 0, -5, 20, 5], [5, 0, 0, 15, 20, 5]],
    "about a plane at x=20": [[5, 0, 0, 15, 20, 5], [25, 0, 0, 35, 20, 5]],
    "about a slanted plane": [[-20, -15, 0, 0, -5, 5], [5, 0, 0, 15, 20, 5]],
    "across the plane": [[-7, 0, 0, 3, 20, 5], [-3, 0, 0, 7, 20, 5]],
    "only the image": [[-15, 0, 0, -5, 20, 5]],
    "cut with the body and its image": 22000.0,
    "names of the image": [
        "F1:+x@F2.1",
        "F1:+y@F2.1",
        "F1:+z@F2.1",
        "F1:-x@F2.1",
        "F1:-y@F2.1",
        "F1:-z@F2.1",
    ],
}


def observe():
    return {
        "about YZ": _boxes(5, "YZ"),
        "about a plane at x=20": _boxes(5, _plane([20, 0, 0], [1, 0, 0])),
        "about a slanted plane": _boxes(5, _plane([0, 0, 0], [1, 1, 0])),
        "across the plane": _boxes(-3, "YZ"),
        "only the image": _only_image(),
        "cut with the body and its image": _cut(),
        "names of the image": _names(),
    }


def _plane(origin, normal):
    return {"origin": origin, "normal": normal}


def _box(design, name, size, corner):
    length, width, height = size
    design.cmd.solid.box(
        length=length,
        width=width,
        height=height,
        corner=corner,
        operation="new",
        body_name=name,
    )


def _make(design, x, plane):
    """Make a block of 10 x 20 x 5 and its image."""
    _box(design, "Block", (10, 20, 5), [x, 0, 0])
    design.cmd.solid.mirror(bodies=["Block"], plane=plane, body_name="Image")


def _boxes(x, plane, only_image=False):
    with solidcraft.headless() as design:
        _make(design, x, plane)
        if only_image:
            design.cmd.solid.remove(bodies=["Block"])
        boxes = [body["bbox"] for body in design.measure()["bodies"]]
        return sorted([round(n) for n in (*one["min"], *one["max"])] for one in boxes)


def _only_image():
    return _boxes(5, "YZ", only_image=True)


def _cut():
    """Cut a plate of 60 x 40 x 10 with the block and its image."""
    with solidcraft.headless() as design:
        _box(design, "Plate", (60, 40, 10), [-30, -10, 0])
        _make(design, 5, "YZ")
        tools = {"tools": ["Block", "Image"], "keep_tools": False}
        design.cmd.solid.combine(target="Plate", operation="cut", **tools)
        return round(design.measure()["total"]["volume_mm3"], 3)


def _names():
    with solidcraft.headless() as design:
        _make(design, 5, "YZ")
        return sorted(
            one["name"] for one in design.body_topology(body="Image")["faces"]
        )
