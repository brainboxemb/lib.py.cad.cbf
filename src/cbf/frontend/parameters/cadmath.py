"""Calculate with parameters, so that the CAD program knows the calculation too.

Every function also works with ordinary numbers. Angles are in degrees.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: A list of separate functions, each easy to follow.
"""

import math
from typing import Any

from cbf.errors import InvalidModelError
from cbf.ir import formulas, linked
from cbf.ir.formulas import ANGLE, NONE
from cbf.ir.linked import Calculation, is_number, value_of

__all__ = [
    "abs",
    "atan",
    "ceil",
    "cos",
    "floor",
    "half",
    "max",
    "midpoint",
    "min",
    "round",
    "sin",
    "sqrt",
    "tan",
    "value",
]


def value(number: float) -> float:
    """Return only the number that a parameter has now, without the link.

    ---
    api: [API-CADMATH-VALUE]
    rules: [PARAMETER-06]
    """
    return value_of(_checked(number))


def min(*numbers: float) -> float:
    """Return the smallest number.

    ---
    api: [API-CADMATH-MIN]
    """
    return linked.smallest(*_two_or_more("min", numbers))


def max(*numbers: float) -> float:
    """Return the largest number.

    ---
    api: [API-CADMATH-MAX]
    """
    return linked.largest(*_two_or_more("max", numbers))


def abs(number: float) -> float:
    """Return a number without its minus sign.

    ---
    api: [API-CADMATH-ABS]
    """
    result = math.fabs(value_of(_checked(number)))
    if not isinstance(number, Calculation):
        return result
    formula = number.formula
    return linked.call("abs", result, (formula,), formula.dimension, number)


def half(number: float) -> float:
    """Return half of a number.

    ---
    api: [API-CADMATH-HALF]
    """
    return _checked(number) / 2


def midpoint(a: float, b: float) -> float:
    """Return the number in the middle between two numbers.

    ---
    api: [API-CADMATH-MIDPOINT]
    """
    return (_checked(a) + _checked(b)) / 2


def sqrt(number: float) -> float:
    """Return the square root of a number.

    ---
    api: [API-CADMATH-SQRT]
    """
    if value_of(_checked(number)) < 0:
        raise InvalidModelError(f"There is no square root of {value_of(number):g}.")
    return linked.root(number)


def floor(number: float) -> int:
    """Return the whole number below a number.

    ---
    api: [API-CADMATH-FLOOR]
    """
    return linked.whole("floor", math.floor(value_of(_checked(number))), number)


def ceil(number: float) -> int:
    """Return the whole number above a number.

    ---
    api: [API-CADMATH-CEIL]
    """
    return linked.whole("ceil", math.ceil(value_of(_checked(number))), number)


def round(number: float) -> int:
    """Return the nearest whole number; a half goes away from zero.

    Python itself rounds a half to the nearest even number, and the CAD programs do not.

    ---
    api: [API-CADMATH-ROUND]
    probes: [PROBE-PARAMETER-01, PROBE-PARAMETER-02]
    """
    now = value_of(_checked(number))
    nearest = int(math.copysign(math.floor(math.fabs(now) + 0.5), now))
    return linked.whole("round", nearest, number)


def sin(angle: float) -> float:
    """Return the sine of an angle in degrees.

    ---
    api: [API-CADMATH-SIN]
    """
    return _of_angle("sin", angle)


def cos(angle: float) -> float:
    """Return the cosine of an angle in degrees.

    ---
    api: [API-CADMATH-COS]
    """
    return _of_angle("cos", angle)


def tan(angle: float) -> float:
    """Return the tangent of an angle in degrees.

    ---
    api: [API-CADMATH-TAN]
    """
    return _of_angle("tan", angle)


def atan(number: float) -> float:
    """Return the angle in degrees that has this tangent.

    ---
    api: [API-CADMATH-ATAN]
    """
    result = math.degrees(math.atan(value_of(_checked(number))))
    if not isinstance(number, Calculation):
        return result
    inside = formulas.bare(number.formula)
    return linked.call("atan", result, (inside,), ANGLE, number)


def _of_angle(name: str, angle: Any) -> Any:
    result = getattr(math, name)(math.radians(value_of(_checked(angle))))
    if not isinstance(angle, Calculation):
        return result
    formula = linked.as_angle(angle, f"The number in cadmath.{name}").formula
    return linked.call(name, result, (formula,), NONE, angle)


def _checked(number: Any) -> Any:
    if not is_number(number):
        raise InvalidModelError(f"cadmath calculates with numbers, got {number!r}.")
    return number


def _two_or_more(name: str, numbers: tuple[Any, ...]) -> tuple[Any, ...]:
    if len(numbers) < 2:
        raise InvalidModelError(
            f"cadmath.{name} needs two or more numbers, as in cadmath.{name}(6, size)."
        )
    return tuple(_checked(number) for number in numbers)
