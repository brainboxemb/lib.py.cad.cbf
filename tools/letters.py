"""Write the outlines of the letters that CBF gives to MitCAD.

A text without a font uses Liberation Sans. SolidCraft has that font inside, but MitCAD
has another one, and it does not read a font file for us. So the outlines are part of
CBF. They only change with another version of the font. This needs fontTools, which is
no part of CBF:

`python -m tools.letters LiberationSans-Regular.ttf`

---
architecture: [ARCH-REPO-01]
complexity: medium
reason: One function has a case for every step of a pen.
"""

import json
import sys
from pathlib import Path
from typing import Any

OUTPUT = Path(__file__).parents[1] / "src/cbf/backends/mitcad/letters/letters.json"
RANGES = [
    (0x20, 0x7E),  # ASCII
    (0xA0, 0x17F),  # letters with accents, and signs such as ° ± µ ²
    (0x384, 0x3CE),  # Greek
    (0x400, 0x45F),  # Cyrillic
    (0x2010, 0x2044),  # dashes, quotes, bullets
    (0x20A0, 0x20BF),  # currencies
    (0x2100, 0x22FF),  # arrows, fractions and signs for math
]


def read(path: str) -> dict[str, Any]:
    """Return the height of a capital, and how wide each letter is with its outlines."""
    from fontTools.ttLib import TTFont

    font = TTFont(path)
    glyphs, names = font.getGlyphSet(), font.getBestCmap()
    letters = {
        chr(code): [glyphs[names[code]].width, _contours(glyphs, names[code])]
        for first, last in RANGES
        for code in range(first, last + 1)
        if code in names and chr(code).isprintable()
    }
    capital = max(place[1] for place in font["glyf"][names[ord("H")]].coordinates)
    return {"capital": capital, "letters": letters}


def _contours(glyphs: Any, name: str) -> list[list[list[float]]]:
    """Return every contour as its start, and then the points of each line or curve."""
    from fontTools.pens.basePen import decomposeQuadraticSegment
    from fontTools.pens.recordingPen import DecomposingRecordingPen

    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    contours: list[list[list[float]]] = []
    for step, points in pen.value:
        if step == "moveTo":
            contours.append([list(points[0])])
        elif step == "lineTo":
            contours[-1].append(list(points[0]))
        elif step == "qCurveTo" and points[-1] is None:
            raise ValueError(f"{name} has a contour without a point on the line.")
        elif step == "qCurveTo":
            curves = decomposeQuadraticSegment(points)
            contours[-1] += [[*middle, *end] for middle, end in curves]
        elif step == "closePath" and contours[-1][-1][-2:] != contours[-1][0]:
            contours[-1].append(contours[-1][0])
    return contours


if __name__ == "__main__":
    text = json.dumps(read(sys.argv[1]), ensure_ascii=False, separators=(",", ":"))
    OUTPUT.write_text(text.replace('],"', '],\n"') + "\n", encoding="utf-8")
