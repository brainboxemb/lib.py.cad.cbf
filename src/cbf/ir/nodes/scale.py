"""Make a shape larger or smaller.

---
architecture: [ARCH-IR-01, ARCH-SCALE-01]
"""

from dataclasses import dataclass, field

from cbf.ir.nodes.base import Node
from cbf.ir.values import (
    UNKNOWN_SOURCE,
    Factor,
    Source,
    Vector,
    fixed,
    ratio,
    size,
    vector,
)


@dataclass(frozen=True)
class Scale(Node):
    """A shape of which every distance to a fixed point is multiplied.

    ---
    architecture: [ARCH-SCALE-01]
    """

    child: Node
    factors: tuple[Factor, Factor, Factor]
    """Along X, Y and Z. No lengths, so another unit does not change them."""
    pivot: Vector
    """The point that stays where it is."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        if len(set(self.factors)) == 1:
            factors = (ratio(self.factors[0], "factor"),) * 3
        else:
            for one, name in zip(self.factors, ("x", "y", "z"), strict=True):
                fixed(one, name)
            factors = tuple(map(size, self.factors, ("x", "y", "z")))
        object.__setattr__(self, "factors", factors)
        object.__setattr__(self, "pivot", vector(self.pivot, "pivot"))
