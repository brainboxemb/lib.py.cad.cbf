"""Formulas: how a number follows from the parameters of a model.

A formula is a sum of terms, and a term is a number times some factors, such as 2 times
wall. In that form equal formulas look the same, and what is added and taken away again
disappears by itself.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: The kinds of factors stand beside the arithmetic that uses them.
"""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from enum import Enum
from functools import partial
from typing import NoReturn, Protocol

from cbf.errors import InvalidModelError

_NOTHING = 1e-12
"""A term that is smaller than this is only a rounding error."""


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
    """A parameter.

    Without a name it is only equal to itself. With one it is also equal to that of the
    same model file, loaded again.
    """

    kind: Kind
    value: float
    formula: "Formula"
    """What its value follows from; it can be only a number."""
    number: int
    """Parameters that were made earlier have a lower number."""
    find_name: Callable[[], str] = field(repr=False)
    line: tuple[str, int] = ("<unknown>", 0)
    """The file and the line that made it."""

    def __eq__(self, other: object) -> bool:
        if self is other:
            return True
        if not isinstance(other, Named):
            return NotImplemented
        if (self.kind, self.value) != (other.kind, other.value):
            return False
        try:
            return self.name == other.name and self.formula == other.formula
        except InvalidModelError:  # One of them has no name yet.
            return False

    def __hash__(self) -> int:
        return hash((self.kind, self.value))

    def __reduce__(self) -> tuple[type, tuple[object, ...]]:
        """Go to another process with only the name, and not with the whole file."""
        try:
            find_name = partial(str, self.name)
        except InvalidModelError as error:
            find_name = partial(_refuse, str(error))
        made = (self.kind, self.value, self.formula, self.number, find_name, self.line)
        return Named, made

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


def _refuse(message: str) -> NoReturn:
    raise InvalidModelError(message)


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
    if any(one.unit == MILLIMETER for one in formulas):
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
