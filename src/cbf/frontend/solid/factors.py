"""How many times as large a solid gets along each axis.

---
architecture: [ARCH-SCALE-01]
"""

from cbf.errors import InvalidModelError


def factors_of(factor: float | None, *axes: float | None) -> tuple[float, ...]:
    """Return a factor for each axis, from one for all or from those that are given.

    ---
    rules: [SCALE-01]
    """
    is_by_axis = any(one is not None for one in axes)
    if (factor is not None) == is_by_axis:
        raise InvalidModelError(
            "scale needs one factor, as in scale(2), or a factor for each axis, as in "
            "scale(x=2, z=0.5)."
        )
    if is_by_axis:
        return tuple(1 if one is None else one for one in axes)
    return (factor,) * len(axes)
