"""Draw letters in SolidCraft, alone and together with something else.

---
id: PROBE-TEXT-01
question: Which font does SolidCraft have itself, and do the holes in letters stay open?
program: solidcraft
version: 0.77.0
conclusion: >-
  It has Liberation Sans inside, without bold letters, and refuses a font that is not
  installed. A character that the font does not have gives only a warning. The height is
  that of a capital, and letters are not moved closer together. The hole in an O is no
  material, but it is filled when we mirror or repeat the curves, or when a second
  letter crosses it. In a frame around an O, the hole of
  the O stays open. Where two parts of one letter cross, as in Å, it leaves the
  material out.
---
"""

import solidcraft

from cbf.backends import Command
from cbf.backends.solidcraft.builder import call
from cbf.errors import BackendError

RING = 35.855
"""The area of an O of 10 mm high."""
EXPECTED = {
    "an O": [RING],
    "an H, 14.09 high": [66.016],
    "width of AVA": 40.9,
    "a font that is not there": "refused",
    "bold without a font": "refused",
    "a character that is not there": "a warning",
    "an O and its image": [RING, 83.313],
    "an O that is repeated": [RING, 83.313],
    "two O that cross": [113.859],
    "an O in a frame of 400": [352.542],
    "Å, of which the parts cross": [28.984, 5.204],
}


def observe():
    letter = {"text": "O", "height": 10}
    frame = {"points": [[-4, -5], [16, -5], [16, 15], [-4, 15]], "closed": True}
    second = Command("sketch.text", {**letter, "at": [3, 0]})
    return {
        "an O": _areas(letter),
        "an H, 14.09 high": _areas({"text": "H", "height": 14.09}),
        "width of AVA": _width({"text": "AVA", "height": 14.09}),
        "a font that is not there": _areas({**letter, "font": "Nosuchfont"}),
        "bold without a font": _areas({**letter, "bold": True}),
        "a character that is not there": _warning("中"),
        "an O and its image": _areas(letter, _repeat("sketch.mirror", line="y")),
        "an O that is repeated": _areas(
            letter,
            _repeat("sketch.pattern.rectangular", dir=[1, 0], count=2, spacing=20),
        ),
        "two O that cross": _areas(letter, lambda _: second),
        "an O in a frame of 400": _areas(
            letter, lambda _: Command("sketch.line", frame)
        ),
        "Å, of which the parts cross": _areas({"text": "Å", "height": 10}),
    }


def _repeat(name, **way):
    return lambda curves: Command(name, {"entities": curves, **way})


def _draw(design, text):
    call(design, Command("sketch.create", {"plane": "XY"}))
    return call(design, Command("sketch.text", {"at": [0, 0], **text}))


def _extrude(design):
    call(design, Command("sketch.finish", {}))
    call(design, Command("solid.extrude", {"distance": 1, "profiles": "all"}))
    return design.measure()["bodies"]


def _areas(text, after=None):
    """Return the areas of what is drawn, the volumes of a solid of 1 mm high."""
    with solidcraft.headless() as design:
        try:
            _draw(design, text)
        except BackendError:
            return "refused"
        if after:
            drawn = call(design, Command("sketch.inspect", {}))["curves"]
            call(design, after([curve["id"] for curve in drawn]))
        return [round(body["volume_mm3"], 3) for body in _extrude(design)]


def _width(text):
    with solidcraft.headless() as design:
        _draw(design, text)
        boxes = [body["bbox"] for body in _extrude(design)]
    right = max(box["max"][0] for box in boxes)
    return round(right - min(box["min"][0] for box in boxes), 3)


def _warning(text):
    with solidcraft.headless() as design:
        warnings = _draw(design, {"text": text, "height": 10}).get("warnings")
    return "a warning" if warnings else "nothing"
