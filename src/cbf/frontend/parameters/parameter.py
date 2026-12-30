"""A size that has a name in the CAD program, and can be changed there.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: It explains every way in which an author can give a wrong value.
"""

from enum import Enum
from itertools import count
from typing import Any

from cbf.errors import InvalidModelError
from cbf.frontend.parameters.expression import Expression, text_of
from cbf.frontend.source import model_frame
from cbf.ir import Source, formulas
from cbf.ir.formulas import Kind, Named
from cbf.ir.linked import (
    Calculation,
    as_angle,
    as_count,
    as_length,
    formula_of,
    is_number,
    value_of,
)

IMPORTED = "__cbf_imported__"
"""A model file with this name in it was imported by another one."""

_numbers = count(1)


class Type(Enum):
    """What the number of a parameter means.

    ---
    api: [API-TYPE]
    """

    LENGTH = "length"
    ANGLE = "angle"
    COUNT = "count"
    RATIO = "ratio"


class Parameter(Expression):
    """A size with a name in the CAD program, where you can change it.

    ---
    api: [API-PARAMETER]
    rules: [PARAMETER-01, PARAMETER-02, PARAMETER-03, PARAMETER-07]
    architecture: [ARCH-PARAMETER-01]
    """

    def __new__(cls, value: float, type: Type | None = None) -> Any:
        """Give an ordinary number when another model file imports this one."""
        kind = _kind(value, type)
        checked = _as_kind(value, kind)
        frame = model_frame()
        if IMPORTED in frame.f_globals:
            return value_of(value)
        made = object.__new__(cls)
        place = Source(frame.f_code.co_filename, frame.f_lineno)
        made._names = frame.f_globals
        made._place = place
        formula = formula_of(checked)
        named = Named(
            kind,
            value_of(value),
            formula,
            next(_numbers),
            made._name,
            (place.file, place.line),
        )
        Expression.__init__(made, value_of(value), formulas.of(named))
        return made

    def __init__(self, value: float, type: Type | None = None) -> None:
        """Do nothing: everything is ready, and a number would lose its value."""

    def _name(self) -> str:
        """Find the name that the author gave it.

        ---
        rules: [PARAMETER-02]
        """
        for name, value in self._names.items():
            if value is self:
                return name
        raise InvalidModelError(
            f"{self._place}: This Parameter has no name. Give it one at the top of the "
            "file, as in size = Parameter(80)."
        )


def _kind(value: object, given: object) -> Kind:
    """Return what the parameter is: what the author says, or what the formula is.

    ---
    rules: [PARAMETER-03, PARAMETER-04]
    """
    if not is_number(value):
        raise InvalidModelError(
            f"A Parameter needs a number, as in Parameter(80), got {value!r}."
        )
    if isinstance(given, Type):
        return Kind[given.name]
    if given is not None:
        raise InvalidModelError(
            f"The type of a Parameter is a Type, such as {Type.COUNT}, got {given!r}."
        )
    if not isinstance(value, Calculation):
        return Kind.LENGTH
    if formulas.bare(value.formula).is_whole:
        return Kind.COUNT
    dimension = value.formula.dimension
    if dimension == formulas.NONE:
        return Kind.RATIO
    return Kind.ANGLE if dimension.angle else Kind.LENGTH


def _as_kind(value: Any, kind: Kind) -> Any:
    """Check that a value fits its type."""
    if not isinstance(value, Calculation):
        if kind is Kind.COUNT and value != int(value):
            raise InvalidModelError(f"A count must be a whole number, got {value!r}.")
        return value
    match kind:
        case Kind.LENGTH:
            return as_length(value, text_of(value))
        case Kind.ANGLE:
            return as_angle(value, text_of(value))
        case Kind.COUNT:
            return as_count(value, text_of(value))
    return Expression(value.now, formulas.bare(value.formula))
