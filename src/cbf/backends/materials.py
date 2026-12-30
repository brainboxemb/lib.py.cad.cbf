"""Use a material that a CAD program has already, or find a name that is free.

---
architecture: [ARCH-MATERIAL-01]
"""

from collections.abc import Iterable
from typing import Any

from cbf.ir import Material


def known_or_free(
    wanted: Material, known: Iterable[dict[str, Any]], density: str
) -> tuple[dict[str, Any] | None, str]:
    """Return the material of the program that is the same, and the name to use.

    A program does not let us use the name of its own Steel for another density
    or color. Then the density comes behind the name.

    ---
    rules: [COMPONENT-09, COMPONENT-11]
    probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
    """
    for one in known:
        if one["name"].casefold() == wanted.name.casefold():
            if one[density] == wanted.density and not wanted.color:
                return one, one["name"]
            return None, str(wanted)
    return None, wanted.name
