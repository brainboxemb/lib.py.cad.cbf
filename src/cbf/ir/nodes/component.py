"""A part with a name.

---
architecture: [ARCH-IR-01, ARCH-COMPONENT-01]
"""

from dataclasses import dataclass, field

from cbf.errors import InvalidModelError
from cbf.ir.nodes.base import Node
from cbf.ir.nodes.looks import Material
from cbf.ir.values import UNKNOWN_SOURCE, Source

_LONGEST = 128


@dataclass(frozen=True)
class Component(Node):
    """Solids and other components that belong together, around an origin of their own.

    ---
    architecture: [ARCH-COMPONENT-01]
    """

    name: str
    parts: tuple[Node, ...]
    color: str | None = None
    """Such as #ff8800, for its own solids and not for the components in it."""
    material: Material | None = None
    linked_name: str | None = field(default=None, compare=False, repr=False)
    """The name with the sizes that follow a parameter, for when two different parts
    would have the same name without them."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


def component_name(value: object) -> str:
    """Return a name that both CAD programs can use, or explain what is wrong.

    ---
    rules: [COMPONENT-03]
    probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
    """
    if not isinstance(value, str) or not value.strip():
        raise InvalidModelError(
            f"A component needs a name, as in Component('Knob'), got {value!r}."
        )
    name = value.strip()
    if len(name) > _LONGEST:
        raise InvalidModelError(
            f"The name of a component has at most {_LONGEST} characters, and this one "
            f"has {len(name)}."
        )
    if name.lower() == "root":
        raise InvalidModelError(
            f"A CAD program uses the name {name!r} for the design itself. Give the "
            "component another name."
        )
    return name
