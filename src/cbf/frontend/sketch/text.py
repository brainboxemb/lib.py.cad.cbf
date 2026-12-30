"""Letters on a sketch.

---
api: [API-TEXT]
architecture: [ARCH-TEXT-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Align
from cbf.frontend.sketch.profile import Profile
from cbf.frontend.source import model_line


class Text(Profile):
    """One line of text with its middle at the origin of the sketch.

    ---
    api: [API-TEXT]
    rules: [TEXT-01, TEXT-02, TEXT-04]
    """

    def __init__(
        self,
        text: str,
        *,
        height: float,
        align: Align = Align.CENTER,
        font: str | None = None,
        bold: bool = False,
    ) -> None:
        if not isinstance(align, Align):
            raise InvalidModelError(
                f"align must be one of Align, such as Align.LEFT, got {align!r}."
            )
        node = ir.Text(text, height, align.value, font, bold, source=model_line())
        super().__init__(node)
