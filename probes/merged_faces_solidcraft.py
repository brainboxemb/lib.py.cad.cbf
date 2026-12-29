"""Ask SolidCraft which face is at a point, after two flush faces became one.

---
id: PROBE-EDGE-04
question: Can we find a face again when it became one with a flush face?
program: solidcraft
version: 0.75.0
conclusion: >-
  Yes, with a point. The new face has only the name of the first shape. SolidCraft gives
  a point on every face before the shapes are combined, and afterwards it tells which
  face is at that point. A face that is gone has its point in the material or in the
  air.
---
"""

import solidcraft

EXPECTED = {
    "second top": "F1:+z",
    "far end of the second": "F2:+x",
    "side against the first": "inside",
    "second top, cut lower": "outside",
}


def observe():
    joined = _after({}, "join")
    lower = _after({"height": 4, "corner": [20, -10, 1]}, "cut")
    return {
        "second top": joined["F2:+z"],
        "far end of the second": joined["F2:+x"],
        "side against the first": joined["F2:-x"],
        "second top, cut lower": lower["F2:+z"],
    }


def _after(changes, operation):
    """Combine a second box with the first, and find the faces of the second."""
    long = {"length": 60 if operation == "cut" else 40}
    first = {"width": 20, "height": 10, "corner": [-20, -10, -5], **long}
    second = {"length": 20, "width": 20, "height": 10, "corner": [20, -10, -5]}
    with solidcraft.headless() as design:
        design.cmd.solid.box(**first, operation="new", body_name="A")
        design.cmd.solid.box(**{**second, **changes}, operation="new", body_name="B")
        faces = design.body_topology(body="B")["faces"]
        design.cmd.solid.combine(
            operation=operation, target="A", tools=["B"], keep_tools=False
        )
        points = [face["point"] for face in faces]
        found = design.cmd.inspect.classify_points(body="A", points=points)["results"]
        return {
            face["name"]: place.get("face", place["class"])
            for face, place in zip(faces, found, strict=True)
        }
