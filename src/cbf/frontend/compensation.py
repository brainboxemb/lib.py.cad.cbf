"""What a printer needs, apart from the room that a design needs.

---
architecture: [ARCH-COMPENSATION-01]
"""

from dataclasses import dataclass, field

from cbf.errors import InvalidModelError
from cbf.ir import values
from cbf.ir.linked import largest, smallest


@dataclass(frozen=True)
class Compensation:
    """How much a printer makes each side of a part too large.

    ---
    api: [API-COMPENSATION]
    rules: [COMPENSATION-01, COMPENSATION-02, COMPENSATION-04]
    architecture: [ARCH-COMPENSATION-01]
    """

    fixed: float = 0
    relative: float = field(kw_only=True, default=0)
    minimum: float | None = field(kw_only=True, default=None)
    maximum: float | None = field(kw_only=True, default=None)

    def __post_init__(self) -> None:
        checked = {
            "fixed": values.number(self.fixed, "fixed"),
            "relative": values.share(self.relative, "relative"),
        }
        for name in ("minimum", "maximum"):
            if getattr(self, name) is not None:
                checked[name] = values.number(getattr(self, name), name)
        for name, value in checked.items():
            object.__setattr__(self, name, value)
        if None not in (self.minimum, self.maximum) and self.minimum > self.maximum:
            raise InvalidModelError(
                f"minimum must not be above maximum, got {self.minimum:g} and "
                f"{self.maximum:g}."
            )


def grow(size: float, compensation: Compensation, *, sides: int = 2) -> float:
    """Return the size of a hole that is right after printing.

    ---
    api: [API-GROW]
    rules: [COMPENSATION-01, COMPENSATION-02, COMPENSATION-04]
    """
    return _changed("grow", size, compensation, sides, 1)


def shrink(size: float, compensation: Compensation, *, sides: int = 2) -> float:
    """Return the size of a pin that is right after printing.

    ---
    api: [API-SHRINK]
    rules: [COMPENSATION-01, COMPENSATION-02, COMPENSATION-04]
    """
    return _changed("shrink", size, compensation, sides, -1)


def compensation_of(compensation: Compensation | None) -> Compensation:
    """Return the compensation, or explain how to make one. Without one it is 0."""
    if compensation is None:
        return Compensation()
    if not isinstance(compensation, Compensation):
        raise InvalidModelError(
            "compensation must be a Compensation, as in Compensation(0.1), got "
            f"{compensation!r}."
        )
    return compensation


def side_of(compensation: Compensation | None, size: float) -> float:
    """Return how far one side of this size has to move.

    ---
    rules: [COMPENSATION-01, COMPENSATION-02]
    """
    about = compensation_of(compensation)
    side = about.fixed + size * about.relative
    if about.minimum is not None:
        side = largest(side, about.minimum)
    if about.maximum is not None:
        side = smallest(side, about.maximum)
    return side


def _changed(
    name: str, size: float, compensation: Compensation, sides: int, way: int
) -> float:
    """Return a size of which one or two sides moved."""
    if type(sides) is not int or sides not in (1, 2):
        raise InvalidModelError(f"sides must be 1 or 2, got {sides!r}.")
    if compensation is None:
        raise InvalidModelError(
            f"{name} needs a Compensation, as in {name}(10, Compensation(0.1))."
        )
    checked = values.size(size, "size")
    result = checked + way * sides * side_of(compensation, checked)
    if result <= 0:
        raise InvalidModelError(
            f"{name} leaves nothing of a size of {checked:g}, because its "
            f"compensation is {side_of(compensation, checked):g} for each side."
        )
    return result
