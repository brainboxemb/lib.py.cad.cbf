"""Letters, as one of the 2D shapes.

---
architecture: [ARCH-IR-01, ARCH-TEXT-01]
"""

from dataclasses import dataclass
from typing import Literal

from cbf.errors import InvalidModelError
from cbf.ir.nodes.sketches import Flat
from cbf.ir.values import Length, size

_CROSSING = "ÅÇçĘęĮţų"
"""Letters of the font without a name that have a part that crosses the letter."""


@dataclass(frozen=True)
class Text(Flat):
    """One line of letters, halfway the height of a capital at the origin.

    ---
    architecture: [ARCH-TEXT-01]
    probes: [PROBE-TEXT-01, PROBE-TEXT-02]
    """

    text: str
    height: Length
    """How high a capital is."""
    align: Literal["left", "center", "right"] = "center"
    """Which end of the line is at the origin."""
    font: str | None = None
    """The family of an installed font; None is a font that every backend has."""
    bold: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "height", size(self.height, "height"))
        if not isinstance(self.text, str) or not self.text.strip():
            raise InvalidModelError(f"text must have letters, got {self.text!r}.")
        if not self.text.isprintable():
            raise InvalidModelError(
                f"text must be one line without tabs, got {self.text!r}. Make a Text "
                "for every line."
            )
        self._check_font()

    def _check_font(self) -> None:
        if self.font is None:
            if self.bold:
                raise InvalidModelError(
                    'bold needs a font, as in font="Arial", bold=True. The font '
                    "that you get without a name has no bold letters."
                )
            if found := [one for one in self.text if one in _CROSSING]:
                raise InvalidModelError(
                    f"Not every CAD program can make {', '.join(found)} without a "
                    "font. Name an installed font, and look whether it comes out well."
                )
            return
        if not isinstance(self.font, str) or not self.font.strip():
            raise InvalidModelError(f"font must be a name, got {self.font!r}.")
        if self.font.lower().endswith((".ttf", ".otf", ".ttc")):
            raise InvalidModelError(
                f"font must be the name of an installed font, got {self.font!r}. "
                "Install the file first, because not every CAD program reads it."
            )
