"""What a component looks like, and what it is made of.

---
architecture: [ARCH-IR-01, ARCH-MATERIAL-01]
"""

import re
from dataclasses import dataclass

from cbf.errors import InvalidModelError
from cbf.ir.values import Density, number

_LONGEST = 128
"""How many bytes the name of a material has at most in SolidCraft."""
_HEAVIEST = 1000


@dataclass(frozen=True)
class Material:
    """What a solid is made of. It has no length, so the unit does not matter.

    ---
    rules: [COMPONENT-09, COMPONENT-11]
    probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
    """

    name: str
    density: Density
    """In grams per cubic centimeter."""
    color: str | None = None
    """What a component of this material looks like, without a color of its own."""

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidModelError(
                "A material needs a name, as in Material('PETG', density=1.27), got "
                f"{self.name!r}."
            )
        name = self.name.strip()
        if len(name.encode()) > _LONGEST or not name.isprintable():
            raise InvalidModelError(
                f"The name of a material is one line of at most {_LONGEST} characters."
            )
        density = number(self.density, "density")
        if not 0 < density <= _HEAVIEST:
            raise InvalidModelError(
                f"density must be greater than 0 and at most {_HEAVIEST} g/cm³, got "
                f"{density:g}."
            )
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "density", density)
        if self.color is not None:
            object.__setattr__(self, "color", color(self.color))

    def __str__(self) -> str:
        return f"{self.name} ({self.density:g} g/cm³)"

    def describe(self) -> str:
        """Return all that makes this material another one than its namesake."""
        return f"{self}, {self.color or 'without a color'}"


def color(value: object) -> str:
    """Return a color in small letters, or explain how to write one.

    ---
    rules: [COMPONENT-08]
    """
    if not isinstance(value, str) or not re.fullmatch("#[0-9a-fA-F]{6}", value):
        raise InvalidModelError(f"color must be like '#ff8800', got {value!r}.")
    return value.lower()
