"""Read sizes that an author can give in two ways.

---
api: [API-CYLINDER, API-SPHERE, API-CONE, API-CIRCLE]
"""

from cbf.errors import InvalidModelError


def diameter(shape: str, d: float | None, r: float | None, prefix: str = "") -> float:
    """Return the diameter from the one of both that was given."""
    if (d is None) == (r is None):
        raise InvalidModelError(
            f"Give a {shape} either {prefix}d or {prefix}r, not both."
        )
    return d if r is None else r * 2
