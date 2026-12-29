"""What holds for every operation on two shapes.

---
architecture: [ARCH-COPY-01, ARCH-THROUGH-01]
"""

from cbf.errors import InvalidModelError


def refuse_opening(*shapes: object) -> None:
    """Refuse an extrude through everything where a solid with a size is needed.

    ---
    rules: [THROUGH-03]
    architecture: [ARCH-THROUGH-01]
    """
    if any(getattr(shape, "is_opening", False) for shape in shapes):
        raise InvalidModelError(
            "An extrude with through_all=True has no size of its own. You can only cut "
            "with it, as in plate - opening."
        )


def refuse_itself(first: object, second: object) -> None:
    """Refuse a shape that is combined with itself.

    at, move and rotate change the shape itself, so hole.at(x=5) + hole.at(x=9) is twice
    the same shape at the last place.

    ---
    rules: [COPY-02]
    """
    if first is second:
        raise InvalidModelError(
            "This combines a shape with itself. at, move and rotate change the shape "
            "itself; use copy() first to get a second one, as in hole.copy().at(x=15)."
        )
