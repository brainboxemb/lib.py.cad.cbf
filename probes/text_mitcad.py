"""Draw letters in MitCAD, with a font of its own and with outlines from us.

---
id: PROBE-TEXT-02
question: >-
  Can MitCAD draw the same letters as SolidCraft, and which areas are the letters?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. It has Droid Sans inside, not Liberation Sans, and refuses to read a font file.
  But it takes outlines from us, and then every letter has the size that SolidCraft
  gives it, when we switch off that it moves letters closer together. For a font that is
  not installed it takes Droid Sans, with a warning. A character that the font does not
  have gives no warning. The hole in a letter is an area like any other, and the answer
  tells that it is a hole. A pattern on a sketch does not take a text.
---
"""

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.letters import FONT, outlines
from cbf.errors import BackendError

PLANE = {"origin": [0, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
LIKE_SOLIDCRAFT = {"cap_height": True, "pen_align": True}
EXPECTED = {
    "an O with our outlines": 35.855,
    "the hole in that O": 47.458,
    "an H with our outlines, 14.09 high": 66.016,
    "an H with its own font": 60.165,
    "width of AVA": 40.9,
    "a font that is not there": "another font",
    "a font file": "refused",
    "a pattern of a text": "refused",
}


def observe():
    return {
        "an O with our outlines": _area(_ours("O", 10), "text_ink"),
        "the hole in that O": _area(_ours("O", 10), "text_openings"),
        "an H with our outlines, 14.09 high": _area(_ours("H", 14.09), "text_ink"),
        "an H with its own font": _area({"text": "H", "height": 14.09}, "text_ink"),
        "width of AVA": _width(_ours("AVA", 14.09)),
        "a font that is not there": _other_font(),
        "a font file": _refused({"font_file": "/fonts/letters.ttf"}),
        "a pattern of a text": _refused({}, repeat=True),
    }


def _ours(text, height):
    letters = outlines(ir.Text(text, height))
    return {"text": text, "height": height, "font": FONT, "glyphs": letters}


def _draw(cad, text):
    empty = {"entities": [], "constraints": [], "dimensions": []}
    sketch = {"type": "sketch", "plane": "xy", "frame": PLANE, **empty}
    cad.design.run(Command("add_feature", {"uid": "F1", "def": sketch}))
    params = {"sketch": "F1", "at": [0, 0], "no_kerning": True, **LIKE_SOLIDCRAFT}
    cad.design.run(Command("sketch.add_text", {**params, **text}))


def _areas(cad, kind):
    how = {"sketch": "F1", "texts": True, "measures": True}
    return [one for one in cad.design.query("profiles", **how) if one.get(kind)]


def _area(text, kind):
    with MitCad() as cad:
        _draw(cad, text)
        return round(sum(one["area"] for one in _areas(cad, kind)), 3)


def _width(text):
    with MitCad() as cad:
        _draw(cad, text)
        boxes = [one["box"] for one in _areas(cad, "text_ink")]
    return round(max(high[0] for _, high in boxes) - min(low[0] for low, _ in boxes), 3)


def _other_font():
    with MitCad() as cad:
        _draw(cad, {"text": "H", "height": 10, "font": "Nosuchfont"})
        (text,) = cad.design.query("sketch", uid="F1")["texts"]
    return "another font" if text["fallback"] else text["family"]


def _refused(details, repeat=False):
    with MitCad() as cad:
        try:
            _draw(cad, {"text": "H", "height": 10, **details})
            if repeat:
                row = {"count": [2, 1], "spacing": [20, 1], "direction": [1, 0]}
                params = {"sketch": "F1", "entities": ["t1"], **row}
                cad.design.run(Command("sketch.rectangular_pattern", params))
        except BackendError:
            return "refused"
    return "done"
