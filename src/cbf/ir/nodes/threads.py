"""Name a thread.

---
architecture: [ARCH-IR-01, ARCH-HOLE-01]
"""

import re
from dataclasses import dataclass

from cbf.errors import InvalidModelError

_METRIC = re.compile(r"M(\d+(?:\.\d+)?)(?:x\d+(?:\.\d+)?)?")


@dataclass(frozen=True)
class Thread:
    """A metric thread, by its name in the standard. That name is always in mm."""

    name: str
    """As in M6, or M8x1 for a fine thread. The CAD program knows which ones exist."""
    modeled: bool = False
    """Whether the groove is drawn; without it the program only knows the thread."""

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not _METRIC.fullmatch(self.name):
            raise InvalidModelError(
                f"A thread needs a metric name, as in M6 or M8x1, got {self.name!r}."
            )

    @property
    def diameter(self) -> float:
        """Return its largest diameter, in mm."""
        return float(_METRIC.fullmatch(self.name)[1])
