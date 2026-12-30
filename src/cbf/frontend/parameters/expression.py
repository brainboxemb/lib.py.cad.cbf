"""What an author calculates with a parameter.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: A list of short methods, one for everything that Python can ask a number.
"""

from numbers import Real
from typing import Any, NoReturn

from cbf.errors import InvalidModelError
from cbf.ir import formulas
from cbf.ir.formulas import Formula
from cbf.ir.linked import Calculation, value_of, whole


class Expression(Calculation):
    """A number that follows from parameters.

    It is no real number for Python. So whatever would lose the link with the parameter,
    such as a comparison, gives an error instead of a frozen size.

    ---
    rules: [PARAMETER-06]
    architecture: [ARCH-PARAMETER-01]
    """

    def __init__(self, value: float, formula: Formula) -> None:
        self._now = value
        self.formula = formula

    @property
    def now(self) -> float:
        return self._now

    def make(self, value: float, formula: Formula) -> "Expression":
        return Expression(value, formula)

    def __floordiv__(self, other: float) -> Any:
        parts = self / other
        return whole("floor", int(self.now // value_of(other)), parts)

    def __repr__(self) -> str:
        return f"{self.now:g} ({text_of(self)})"

    def __str__(self) -> str:
        return f"{self.now:g}"

    def __format__(self, spec: str) -> str:
        return format(self.now, spec)

    def _refuse(self, *_: object) -> NoReturn:
        raise InvalidModelError(
            f"{text_of(self)} follows a parameter, so its value can change in the CAD "
            "program. Use cadmath.value(...) for the number that it has now, or a "
            "function of cadmath, such as cadmath.min or cadmath.sqrt."
        )

    __lt__ = __le__ = __gt__ = __ge__ = __eq__ = __ne__ = _refuse
    __bool__ = __float__ = __int__ = __index__ = _refuse
    __round__ = __floor__ = __ceil__ = __trunc__ = __abs__ = __mod__ = _refuse
    __hash__ = object.__hash__


# A point such as (size / 2, 0) is a point, also for a check on numbers.
Real.register(Expression)


def text_of(number: object) -> str:
    """Write a number as the author could write it."""
    if not isinstance(number, Calculation):
        return str(number)
    try:
        return formulas.write(number.formula)
    except InvalidModelError:  # It has no name yet.
        return "This number"
