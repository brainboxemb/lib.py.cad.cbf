"""Numbers that remember how they follow from the parameters of a model.

The tree and the backends calculate with a Linked as with any other number. So a shape
needs no code of its own for parameters.

---
architecture: [ARCH-PARAMETER-01, ARCH-IR-01]
complexity: high
reason: All arithmetic with numbers that follow a parameter is in one place.
"""

import math
from collections.abc import Callable
from typing import Any, Self

from cbf.errors import InvalidModelError
from cbf.ir import formulas
from cbf.ir.formulas import ANGLE, NONE, Dimension, Formula, Function
from cbf.ir.written import write


class Calculation:
    """The arithmetic of a number with a formula. The number is calculated too."""

    formula: Formula

    @property
    def now(self) -> float:
        """The number that it has with the values in the model file."""
        raise NotImplementedError

    def make(self, value: float, formula: Formula) -> Any:
        """Return a result of the same kind."""
        raise NotImplementedError

    def __add__(self, other: object) -> Any:
        if not is_number(other):
            return NotImplemented
        return _result(value_of(self) + value_of(other), _sum(self, other), self, other)

    def __radd__(self, other: object) -> Any:
        if not is_number(other):
            return NotImplemented
        return _result(value_of(other) + value_of(self), _sum(other, self), self)

    def __sub__(self, other: object) -> Any:
        return self + -other if is_number(other) else NotImplemented

    def __rsub__(self, other: object) -> Any:
        return other + -self if is_number(other) else NotImplemented

    def __mul__(self, other: object) -> Any:
        if not is_number(other):
            return NotImplemented
        product = formula_of(self) * formula_of(other)
        return _result(value_of(self) * value_of(other), product, self, other)

    __rmul__ = __mul__

    def __truediv__(self, other: object) -> Any:
        if not is_number(other):
            return NotImplemented
        # The numbers go first, because they refuse a division by zero.
        value = value_of(self) / value_of(other)
        return _result(value, formula_of(self).divided_by(formula_of(other)), self)

    def __rtruediv__(self, other: object) -> Any:
        if not is_number(other):
            return NotImplemented
        value = value_of(other) / value_of(self)
        return _result(value, formula_of(other).divided_by(formula_of(self)), self)

    def __pow__(self, power: object) -> Any:
        if not isinstance(power, int) or power < 1:
            raise InvalidModelError(
                f"A parameter can be raised to 1, 2, 3 and so on, not to {power!r}."
            )
        return self if power == 1 else self * self ** (power - 1)

    def __neg__(self) -> Any:
        return self * -1

    def __pos__(self) -> Self:
        return self


class Linked(Calculation, float):
    """A number in the tree or in a plan that follows from parameters.

    Two of them are the same only with the same formula, because otherwise they become
    different when a parameter changes.
    """

    __slots__ = ("formula",)

    def __new__(cls, value: float, formula: Formula) -> Self:
        made = super().__new__(cls, value)
        made.formula = formula
        return made

    @property
    def now(self) -> float:
        return float.__float__(self)

    def make(self, value: float, formula: Formula) -> "Linked":
        return Linked(value, formula)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Linked):
            return self.now == other.now and self.formula == other.formula
        return False

    def __ne__(self, other: object) -> bool:
        return not self == other

    def __hash__(self) -> int:
        return hash((self.now, self.formula))

    def __getnewargs__(self) -> tuple[float, Formula]:
        return self.now, self.formula

    def __abs__(self) -> "Linked":
        return -self if self.now < 0 else self

    def __round__(self, digits: int | None = None) -> Self:
        """Stay as it is; only a number that is written out has rounding errors."""
        return self

    def __repr__(self) -> str:
        return f"{self.now:g} ({write(self.formula)})"


class LinkedCount(Calculation, int):
    """How many copies there are, when that follows from parameters."""

    formula: Formula

    def __new__(cls, value: int, formula: Formula) -> Self:
        made = super().__new__(cls, value)
        made.formula = formula
        return made

    @property
    def now(self) -> int:
        return int.__int__(self)

    def make(self, value: float, formula: Formula) -> Linked:
        return Linked(value, formula)

    def __getnewargs__(self) -> tuple[int, Formula]:
        return self.now, self.formula

    def __eq__(self, other: object) -> bool:
        if isinstance(other, LinkedCount):
            return self.now == other.now and self.formula == other.formula
        return False

    def __ne__(self, other: object) -> bool:
        return not self == other

    def __hash__(self) -> int:
        return hash((self.now, self.formula))

    def __repr__(self) -> str:
        return f"{self.now} ({write(self.formula)})"


def is_number(value: object) -> bool:
    """Tell whether something is a number, with or without a formula."""
    is_plain = isinstance(value, int | float) and not isinstance(value, bool)
    return is_plain or isinstance(value, Calculation)


def value_of(number: Any) -> Any:
    """Return only the number that it is now."""
    return number.now if isinstance(number, Calculation) else number


def formula_of(number: Any) -> Formula:
    """Return the formula; that of a plain number is the number itself."""
    if isinstance(number, Calculation):
        return number.formula
    return formulas.plain(float(number))


def _sum(first: Any, second: Any) -> Formula:
    return formula_of(first) + formula_of(second)


def _result(value: float, formula: Formula, *inputs: Any) -> Any:
    """Return a number that is as the inputs, or a plain one when nothing can change."""
    if formula.is_fixed:
        return _fixed(value, formula)
    return next(one for one in inputs if isinstance(one, Calculation)).make(
        value, formula
    )


def _fixed(value: float, formula: Formula) -> float:
    """Return the number of a formula in which no parameter is left.

    The value was calculated with a parameter. Its last digit can depend on that, and
    then it is another number in every configuration. The one in the formula is not.

    ---
    architecture: [ARCH-PARAMETER-01]
    rules: [CONFIGURATION-03]
    """
    if isinstance(value, int) or len(formula.terms) > 1:
        return value
    return float(formula.terms[0][1]) if formula.terms else 0.0


def smallest(*numbers: Any) -> Any:
    """Return the smallest number, also when another one becomes the smallest."""
    return _choose("min", min, numbers)


def largest(*numbers: Any) -> Any:
    """Return the largest number, also when another one becomes the largest."""
    return _choose("max", max, numbers)


def _choose(name: str, choose: Callable[..., float], numbers: tuple[Any, ...]) -> Any:
    value = choose(value_of(number) for number in numbers)
    if not any(isinstance(number, Calculation) for number in numbers):
        return value
    inputs = tuple(dict.fromkeys(formulas.alike(*map(formula_of, numbers))))
    if len(inputs) == 1:
        return _result(value, inputs[0], *numbers)
    return call(name, value, inputs, _dimension_of(inputs), *numbers)


def _dimension_of(inputs: tuple[Formula, ...]) -> Dimension:
    return next((one.dimension for one in inputs if one.terms), NONE)


def call(
    name: str,
    value: float,
    inputs: tuple[Formula, ...],
    dimension: Dimension,
    *numbers: Any,
) -> Any:
    """Return what a function of the CAD program gives for these formulas."""
    formula = formulas.of(Function(name, inputs, dimension))
    unit = next((one.unit for one in inputs if one.unit.name), formulas.AUTHOR)
    return _result(value, Formula(formula.terms, unit), *numbers)


def root(number: Any) -> Any:
    """Return the square root."""
    value = math.sqrt(value_of(number))
    if not isinstance(number, Calculation):
        return value
    formula = number.formula
    if formula.dimension.angle:
        formula = formulas.bare(formula)
    # The root of an area is a length, so a length first becomes an area.
    formula = formula.with_lengths(formula.dimension.length % 2)
    dimension = Dimension(formula.dimension.length // 2)
    return call("sqrt", value, (formula,), dimension, number)


def size_of(step: tuple[Any, ...]) -> Any:
    """Return how long a step is.

    ---
    rules: [PARAMETER-05]
    """
    used = [part for part in step if isinstance(part, Calculation) or part]
    if len(used) == 1:
        return abs(used[0])
    if any(isinstance(part, Calculation) for part in used):
        return root(sum(part * part for part in used))
    return math.hypot(*used)


def as_length(number: Any, name: str) -> Any:
    """Use a number as a length, or explain that it is something else.

    ---
    rules: [PARAMETER-03]
    """
    dimension = number.formula.dimension
    if dimension.angle:
        raise _wrong(number, name, "a length", "Type.LENGTH")
    formula = number.formula.with_lengths(1 - dimension.length)
    return Linked(value_of(number), formula)


def as_angle(number: Any, name: str) -> Any:
    """Use a number as an angle, or explain that it is something else.

    ---
    rules: [PARAMETER-03]
    """
    formula = number.formula
    if formula.dimension == NONE:
        formula = formulas.in_degrees(formula)
    if formula.dimension != ANGLE:
        raise _wrong(number, name, "an angle", "Type.ANGLE")
    return Linked(value_of(number), formula)


def as_count(number: Any, name: str) -> Any:
    """Use a number as a count, or explain that it is not always a whole one.

    ---
    rules: [PARAMETER-03]
    """
    formula = formulas.bare(number.formula)
    if not formula.is_whole:
        raise _wrong(
            number,
            name,
            "a whole number",
            "Type.COUNT",
            " For a calculation, use cadmath.floor, cadmath.ceil or cadmath.round.",
        )
    return LinkedCount(int(value_of(number)), formula)


def as_ratio(number: Any, name: str) -> Any:
    """Use a number as a ratio, or explain that it is something else.

    ---
    rules: [PARAMETER-03]
    """
    if number.formula.dimension != NONE:
        raise _wrong(number, name, "a ratio", "Type.RATIO")
    return Linked(value_of(number), number.formula)


def _wrong(
    number: Any, name: str, wanted: str, kind: str, more: str = ""
) -> InvalidModelError:
    text = write(number.formula)
    dimension = number.formula.dimension
    known = {NONE: "a ratio", ANGLE: "an angle", formulas.LENGTH: "a length"}
    is_what = f", and {text} is {known[dimension]}" if dimension in known else ""
    if text.isidentifier():
        advice = f" Give it that type, as in {text} = Parameter({value_of(number):g}, "
        advice += f"{kind})."
    else:
        advice = " Check the types of the parameters in it."
    return InvalidModelError(f"{name} is {wanted}{is_what}.{advice}{more}")


def whole(name: str, value: int, number: Any) -> Any:
    """Return a number that was made whole; it still means the same.

    ---
    rules: [PARAMETER-04]
    """
    if not isinstance(number, Calculation):
        return value
    formula, dimension = number.formula, number.formula.dimension
    made = formula_of(call(name, value, (formulas.bare(formula),), NONE, number))
    if dimension.angle:
        made = formulas.in_degrees(made)
    return number.make(value, made.with_lengths(dimension.length))


def in_millimeters(number: Any, factor: float, is_length: bool) -> Any:
    """Say in which unit the author wrote, and turn a length into millimeters.

    ---
    architecture: [ARCH-UNITS-01]
    """
    if not isinstance(number, Calculation):
        return number * factor if is_length else number
    value = number.now * factor if is_length else number.now
    kind = LinkedCount if isinstance(number, LinkedCount) else Linked
    return kind(value, number.formula.in_millimeters(factor))
