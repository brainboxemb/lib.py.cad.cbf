"""One model in several sizes, each with a name.

---
architecture: [ARCH-IR-01, ARCH-CONFIGURATION-01]
"""

from dataclasses import dataclass, field

from cbf.ir.formulas import Named
from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Source


@dataclass(frozen=True)
class Configuration(Node):
    """What the model file makes with the values of one configuration."""

    name: str
    child: Node
    parameters: tuple[Named, ...]
    """All parameters of the file, as they are in this configuration."""
    given: tuple[str, ...] = ()
    """The names of the parameters to which the author gave a value here."""


@dataclass(frozen=True)
class Configurations(Node):
    """All configurations of one model, in the order of the author.

    ---
    architecture: [ARCH-CONFIGURATION-01]
    """

    rows: tuple[Configuration, ...]
    active: Configuration
    """The one that a design shows when it is new."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
