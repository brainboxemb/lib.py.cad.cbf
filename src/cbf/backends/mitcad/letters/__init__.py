"""The outlines of the font that a text has when the author names none.

SolidCraft has this font inside and MitCAD does not. So CBF gives MitCAD the outlines,
and a model looks the same on every computer. `tools/letters.py` made the file.

---
architecture: [ARCH-TEXT-01]
probes: [PROBE-TEXT-02]
"""

import json
from functools import cache
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.errors import NotSupportedError

FONT = "Liberation Sans"


@cache
def _letters() -> dict[str, Any]:
    path = Path(__file__).with_name("letters.json")
    return json.loads(path.read_text("utf-8"))


def outlines(shape: ir.Text) -> dict[str, Any]:
    """Return the letters of a text, in parts of the height of a capital.

    `own` tells MitCAD to use them also on a computer that has the font.

    ---
    rules: [TEXT-02, TEXT-04]
    """
    letters, capital = _letters()["letters"], _letters()["capital"]
    if missing := [one for one in dict.fromkeys(shape.text) if one not in letters]:
        raise NotSupportedError(
            f"{shape.source}: CBF has no outlines for {', '.join(missing)}. Name an "
            'installed font that has them, as in font="Arial".'
        )
    glyphs = []
    for one in shape.text:
        advance, contours = letters[one]
        pieces = [_pieces(contour, capital) for contour in contours]
        glyphs.append({"advance": advance / capital, "contours": pieces})
    style = {"font": FONT, "bold": False, "italic": False}
    return {"text": shape.text, **style, "glyphs": glyphs, "own": True}


def _pieces(contour: list[list[float]], capital: float) -> list[list[list[float]]]:
    """Return every line and curve with all its points; the file has no starts."""
    start, *steps = contour
    pieces = []
    for step in steps:
        numbers = [number / capital for number in (*start, *step)]
        pieces.append([list(pair) for pair in zip(*[iter(numbers)] * 2, strict=True)])
        start = step[-2:]
    return pieces
