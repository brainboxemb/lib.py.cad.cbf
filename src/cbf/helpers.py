"""Short calculations for the sizes and places in a model.

They work with ordinary numbers and with parameters. The CAD programs have no such
functions, so there you find the calculation itself, such as `size / 2`.

---
architecture: [ARCH-PARAMETER-01]
"""

from typing import Any

from cbf.errors import InvalidModelError
from cbf.ir.linked import is_number

__all__ = ["half", "midpoint"]


def half(number: float) -> float:
    """Return half of a number.

    ---
    api: [API-HELPERS-HALF]
    """
    return _checked("half", number) / 2


def midpoint(a: float, b: float) -> float:
    """Return the number in the middle between two numbers.

    ---
    api: [API-HELPERS-MIDPOINT]
    """
    return (_checked("midpoint", a) + _checked("midpoint", b)) / 2


def _checked(name: str, number: Any) -> Any:
    if not is_number(number):
        raise InvalidModelError(f"{name} calculates with numbers, got {number!r}.")
    return number
