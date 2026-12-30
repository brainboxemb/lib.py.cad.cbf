"""Formulas: how a number follows from the parameters of a model.

A formula is a sum of terms, and a term is a number times some factors, such as 2 times
wall. In that form equal formulas look the same, and what is added and taken away again
disappears by itself.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: The kinds of factors stand beside the arithmetic that uses them.
"""

import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from enum import Enum
from fractions import Fraction
from typing import Protocol

from cbf.errors import InvalidModelError

_NOTHING = 1e-12
"""A term that is smaller than this is only a rounding error."""

_LARGEST_DIVISOR = 1000


class Kind(Enum):
    """What a parameter holds."""

    LENGTH = "a length"
    ANGLE = "an angle"
    COUNT = "a count"
    RATIO = "a ratio"


@dataclass(frozen=True)
class Dimension:
    """How often a length and an angle are in something: an area has a length twice."""

    length: int = 0
    angle: int = 0

    def times(self, other: "Dimension", power: int = 1) -> "Dimension":
        """Return the dimension of a product."""
        return Dimension(
            self.length + other.length * power, self.angle + other.angle * power
        )


NONE = Dimension()
LENGTH = Dimension(length=1)
ANGLE = Dimension(angle=1)


class Factor(Protocol):
    """Something that a term can be multiplied by."""

    dimension: Dimension
    is_whole: bool
    """Whether it is always a whole number."""


@dataclass(frozen=True)
class Unit:
    """One millimeter, one inch or one degree.

    An author writes a length without a unit. That is the unit without a name, until a
    backend says what it is.
    """

    name: str
    dimension: Dimension = LENGTH
    is_whole = False


AUTHOR = Unit("")
MILLIMETER = Unit("mm")
DEGREE = Unit("deg", ANGLE)


@dataclass(frozen=True, eq=False)
class Named:
    """A parameter, which is only equal to itself."""

    kind: Kind
    value: float
    formula: "Formula"
    """What its value follows from; it can be only a number."""
    number: int
    """Parameters that were made earlier have a lower number."""
    find_name: Callable[[], str] = field(repr=False)

    @property
    def name(self) -> str:
        """The name that the author gave it, or an error when there is none."""
        return self.find_name()

    @property
    def dimension(self) -> Dimension:
        """What its number means."""
        return {Kind.LENGTH: LENGTH, Kind.ANGLE: ANGLE}.get(self.kind, NONE)

    @property
    def is_whole(self) -> bool:
        """Whether it is always a whole number."""
        return self.kind is Kind.COUNT


_WHOLE = ("floor", "ceil", "round")


@dataclass(frozen=True)
class Function:
    """A function of other formulas, such as the smallest of two."""

    name: str
    inputs: tuple["Formula", ...]
    dimension: Dimension

    @property
    def is_whole(self) -> bool:
        """Whether it is always a whole number."""
        chooses = self.name in ("min", "max", "abs")
        return self.name in _WHOLE or (
            chooses and all(one.is_whole for one in self.inputs)
        )


@dataclass(frozen=True)
class Sum:
    """A sum of terms that something is divided by."""

    formula: "Formula"

    @property
    def dimension(self) -> Dimension:
        """What its number means."""
        return self.formula.dimension

    is_whole = False


type Term = frozenset[tuple[Factor, int]]
"""Factors, each with how often it is there; below zero it divides."""

_ONE: Term = frozenset()


@dataclass(frozen=True)
class Formula:
    """A sum of terms, with the number in front of each term."""

    terms: tuple[tuple[Term, float], ...] = ()
    unit: Unit = AUTHOR
    """What a length without a unit is, when one is added."""

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Formula) and dict(self.terms) == dict(other.terms)

    def __hash__(self) -> int:
        return hash(frozenset(self.terms))

    @property
    def dimension(self) -> Dimension:
        """What its number means. Every term has the same dimension."""
        return _dimension(self.terms[0][0]) if self.terms else NONE

    @property
    def is_fixed(self) -> bool:
        """Whether it is the same for all values of the parameters."""
        factors = (factor for term, _ in self.terms for factor, _ in term)
        return all(isinstance(factor, Unit) for factor in factors)

    @property
    def is_whole(self) -> bool:
        """Whether it is always a whole number."""
        return all(
            float(times).is_integer()
            and all(factor.is_whole and power > 0 for factor, power in term)
            for term, times in _without_length(self).terms
        )

    @property
    def parameters(self) -> list[Named]:
        """Every parameter in it, and what those follow from, the first one first."""
        found: dict[int, Named] = {}
        _collect(self, found)
        return [found[number] for number in sorted(found)]

    def __add__(self, other: "Formula") -> "Formula":
        first, second = alike(self, other)
        terms = dict(first.terms)
        for term, times in second.terms:
            terms[term] = terms.get(term, 0) + times
        return _made(terms, first.unit)

    def __mul__(self, other: "Formula") -> "Formula":
        terms: dict[Term, float] = {}
        unit = MILLIMETER if MILLIMETER in (self.unit, other.unit) else AUTHOR
        for first, times in self.terms:
            for second, more in other.terms:
                both = _product(first, second)
                terms[both] = terms.get(both, 0) + times * more
        return _made(terms, unit)

    def times(self, number: float) -> "Formula":
        """Return this formula multiplied by a plain number."""
        return _made({term: times * number for term, times in self.terms}, self.unit)

    def divided_by(self, other: "Formula") -> "Formula":
        """Return this formula divided by another one."""
        if len(other.terms) == 1:
            ((term, times),) = other.terms
            below = frozenset((factor, -power) for factor, power in term)
            return self * Formula(((below, 1 / times),), other.unit)
        return self * Formula(((_power(Sum(other), -1), 1.0),), other.unit)

    def with_lengths(self, more: int) -> "Formula":
        """Multiply by the unit of length that often. The number stays the same."""
        return self * Formula(((_power(self.unit, more), 1.0),))

    def in_millimeters(self, factor: float) -> "Formula":
        """Say what the unit without a name is, everywhere in the formula."""
        result = Formula()
        for term, times in self.terms:
            product = plain(times)
            for one, power in term:
                if one == AUTHOR:
                    product = product.times(factor**power)
                    one = MILLIMETER
                elif isinstance(one, Function):
                    inside = (item.in_millimeters(factor) for item in one.inputs)
                    one = replace(one, inputs=tuple(inside))
                elif isinstance(one, Sum):
                    one = Sum(one.formula.in_millimeters(factor))
                product = product * Formula(((_power(one, power), 1.0),))
            result = product if not result.terms else result + product
        return Formula(result.terms, MILLIMETER)


def plain(number: float) -> Formula:
    """Return a formula that is only a number."""
    return _made({_ONE: number})


def of(factor: Factor) -> Formula:
    """Return a formula that is only one factor."""
    return Formula(((_power(factor, 1), 1.0),))


def alike(*formulas: Formula) -> list[Formula]:
    """Give formulas the same dimension, by adding the unit that an author left out.

    So the 2 in size - 2 is a length, and the 90 in 90 - tilt is an angle.

    ---
    rules: [PARAMETER-04]
    """
    if any(one.unit is MILLIMETER for one in formulas):
        formulas = tuple(replace(one, unit=MILLIMETER) for one in formulas)
    known = [one.dimension for one in formulas if one.terms]
    if any(one.angle for one in known):
        if any(one not in (NONE, ANGLE) for one in known):
            raise InvalidModelError(
                "This mixes an angle with a length. Check the Type of the parameters."
            )
        return [one if one.dimension == ANGLE else in_degrees(one) for one in formulas]
    most = max((one.length for one in known), default=0)
    return [one.with_lengths(most - one.dimension.length) for one in formulas]


def in_degrees(formula: Formula) -> Formula:
    """Read a number without a dimension as degrees."""
    return formula * of(DEGREE)


def bare(formula: Formula) -> Formula:
    """Return only the number of a formula, without what it means."""
    if formula.dimension.angle:
        return formula.divided_by(of(DEGREE))
    return _without_length(formula)


def _without_length(formula: Formula) -> Formula:
    return formula.with_lengths(-formula.dimension.length)


def write(
    formula: Formula, length: str = "", degree: str = "", separator: str = ", "
) -> str:
    """Write a formula as text. Without names for the units it is as in Python.

    Both programs read this notation. Only what stands between the inputs of a function
    differs.
    """
    units = {AUTHOR: length, MILLIMETER: length and "mm", DEGREE: degree}
    text = ""
    for term, times in formula.terms:
        one = _write_term(term, abs(times), units, separator)
        if text:
            text += f" {'-' if times < 0 else '+'} {one}"
        else:
            text = f"-{one}" if times < 0 else one
    return text or "0"


def _write_term(
    term: Term, times: float, units: dict[Unit, str], separator: str
) -> str:
    has_factors = any(not isinstance(one, Unit) for one, _ in term)
    above, below = _fraction(times, has_factors)
    over, under = [], []
    order = sorted(term, key=lambda pair: _order(pair[0]))
    for factor, power in order:
        if isinstance(factor, Unit):
            name = units[factor]
            if name and power > 0 and abs(power) > 1:
                above += f" {name}^{power}"
            elif name and power > 0:
                above += f" {name}"
            elif name:
                # Divided by 20 and by 1 mm is divided by 20 mm.
                below += f" {name}" + (f"^{-power}" if power < -1 else "")
            continue
        written = _write_factor(factor, units, separator)
        (over if power > 0 else under).extend([written] * abs(power))
    if above != "1" or not over:
        over.insert(0, above)
    if below != "1":
        under.append(below)
    # Without brackets, a program can read 20 mm as 20 and then a unit.
    return " * ".join(over) + "".join(
        f" / ({one})" if " " in one else f" / {one}" for one in under
    )


def _write_factor(factor: Factor, units: dict[Unit, str], separator: str) -> str:
    names = (units[AUTHOR], units[DEGREE], separator)
    if isinstance(factor, Named):
        return factor.name
    if isinstance(factor, Function):
        inputs = separator.join(write(one, *names) for one in factor.inputs)
        return f"{factor.name}({inputs})"
    return write(factor.formula, *names)


def _fraction(times: float, has_factors: bool) -> tuple[str, str]:
    """Write a number as something short, such as 1 and 3 for size / 3."""
    text = _digits(times)
    if len(text) <= 5 and not (has_factors and _is_one_part(times)):
        return text, "1"
    near = Fraction(times).limit_denominator(_LARGEST_DIVISOR)
    if near and math.isclose(near, times, rel_tol=1e-12):
        return str(near.numerator), str(near.denominator)
    return text, "1"


def _is_one_part(times: float) -> bool:
    """Tell whether it is a half, a third and so on."""
    return 0 < times < 1 and math.isclose(1 / times, round(1 / times), rel_tol=1e-12)


def _digits(number: float) -> str:
    rounded = round(number, 12)
    return str(int(rounded)) if float(rounded).is_integer() else f"{rounded:.12g}"


def _order(factor: Factor) -> tuple[int, int]:
    """Write units first, then parameters in the order in which they were made."""
    if isinstance(factor, Unit):
        return (0, 0)
    return (1, factor.number) if isinstance(factor, Named) else (2, 0)


def _made(terms: dict[Term, float], unit: Unit = AUTHOR) -> Formula:
    kept = ((term, times) for term, times in terms.items() if abs(times) > _NOTHING)
    return Formula(tuple(kept), unit)


def _power(factor: Factor, power: int) -> Term:
    return frozenset({(factor, power)}) if power else _ONE


def _product(first: Term, second: Term) -> Term:
    powers = dict(first)
    for factor, power in second:
        powers[factor] = powers.get(factor, 0) + power
    return frozenset((factor, power) for factor, power in powers.items() if power)


def _dimension(term: Term) -> Dimension:
    result = NONE
    for factor, power in term:
        result = result.times(factor.dimension, power)
    return result


def _units(formula: Formula) -> Iterable[Factor]:
    for term, _ in formula.terms:
        for factor, _ in term:
            yield factor
            if isinstance(factor, Function):
                for one in factor.inputs:
                    yield from _units(one)
            elif isinstance(factor, Sum):
                yield from _units(factor.formula)


def _collect(formula: Formula, found: dict[int, Named]) -> None:
    for factor in _units(formula):
        if isinstance(factor, Named) and factor.number not in found:
            found[factor.number] = factor
            _collect(factor.formula, found)
