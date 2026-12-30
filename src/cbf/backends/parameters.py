"""Give a CAD program the parameters of a model, and formulas for its sizes.

---
architecture: [ARCH-PARAMETER-01]
complexity: medium
reason: Everything that both programs need for a parameter is in one place.
"""

import re
from collections.abc import Iterator
from dataclasses import dataclass, replace
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.errors import InvalidModelError, NotSupportedError
from cbf.ir.formulas import Kind, Named
from cbf.ir.linked import Calculation
from cbf.ir.values import Vector
from cbf.ir.written import write

_TAKEN = (
    *("mm", "cm", "m", "km", "um", "nm", "in", "inch", "ft", "yd", "mil", "deg", "rad"),
    *("g", "kg", "lb", "pi", "e", "if", "and", "or", "not", "let", "grad", "random"),
    *("min", "max", "abs", "sqrt", "floor", "ceil", "round", "trunc", "sin", "cos"),
    *("tan", "asin", "acos", "atan", "atan2", "sinh", "cosh", "tanh", "exp", "ln"),
    *("log", "log10", "sign", "mod", "pow", "hypot", "sum", "clamp"),
    *("gt", "lt", "ge", "le", "eq", "ne"),
)
"""Names that mean something else in one of the programs, such as a unit."""

_NUMBERED = re.compile(r"d\d+")
"""A program can give such a name to a size itself."""


@dataclass(frozen=True)
class Notation:
    """How a program reads parameters and formulas."""

    command: str
    """The command that adds a parameter."""
    value: str
    """What that command calls the formula."""
    separator: str
    """What stands between the inputs of a function."""


def with_parameters(
    commands: list[Command], units: str, notation: Notation
) -> list[Command]:
    """Write every formula as text, and first make the parameters in them.

    A parameter that no size follows would do nothing in the design, so it is left out.

    ---
    rules: [PARAMETER-01]
    architecture: [ARCH-PARAMETER-01]
    """
    parameters = parameters_in(commands)
    if not parameters:
        return commands
    made = make_parameters(parameters, units, notation)
    return made + with_formulas(commands, notation)


def with_formulas(commands: list[Command], notation: Notation) -> list[Command]:
    """Write every formula as text, and remember the numbers for a message."""
    return [
        replace(
            command, params=written(command.params, notation), numbers=command.params
        )
        for command in commands
    ]


def parameters_in(commands: list[Command]) -> list[Named]:
    """Return the parameters that something in the commands follows, in order."""
    known: dict[int, Named] = {}
    for command in commands:
        for number in _numbers(command.params):
            known |= {one.number: one for one in number.formula.parameters}
    return [known[number] for number in sorted(known)]


def make_parameters(
    parameters: list[Named], units: str, notation: Notation
) -> list[Command]:
    """Return the commands that make the parameters, each with its formula."""
    _refuse_names(parameters)
    return [
        Command(
            notation.command,
            {
                "name": one.name,
                notation.value: definition(one, units, notation),
                "unit": _unit(one, units),
            },
            source=ir.Source(*one.line),
        )
        for one in parameters
    ]


def definition(one: Named, units: str, notation: Notation) -> str:
    """Write what a parameter is: a number with its unit, or a formula."""
    text = write(one.formula, units, "deg", notation.separator)
    unit = _unit(one, units)
    return f"{text} {unit}" if one.formula.is_fixed and unit else text


def _unit(one: Named, units: str) -> str:
    return {Kind.LENGTH: units, Kind.ANGLE: "deg"}.get(one.kind, "")


def _refuse_names(parameters: list[Named]) -> None:
    """Refuse a name that a program cannot use, or uses for something else.

    ---
    rules: [PARAMETER-02, PARAMETER-08]
    probes: [PROBE-PARAMETER-01, PROBE-PARAMETER-02]
    """
    lines: dict[str, ir.Source] = {}
    for one in parameters:
        first = lines.setdefault(one.name, ir.Source(*one.line))
        if first != ir.Source(*one.line):
            raise InvalidModelError(
                f"{ir.Source(*one.line)}: The design already has a parameter "
                f"{one.name!r}, from {first}. Give one of them another name, or make "
                f"one at the top of the file and link it, as in Knob({one.name}="
                f"{one.name})."
            )
        if one.name.lower() in _TAKEN or _NUMBERED.fullmatch(one.name):
            raise InvalidModelError(
                f"{ir.Source(*one.line)}: A parameter cannot have the name "
                f"{one.name!r}, because it means something else in a CAD program. Give "
                "it another name."
            )


class Start(float):
    """The number at which something is drawn, before a formula puts it in place.

    It is another one in every configuration, and that says nothing about the shape.
    """


def start_of(number: float) -> float:
    """Return where to draw something that a formula puts in place afterwards."""
    return Start(number.now) if isinstance(number, Calculation) else number


def follows(value: Any) -> bool:
    """Tell whether something, or what is in it, follows a parameter."""
    return next(_numbers(value), None) is not None


def _numbers(value: Any) -> Iterator[Any]:
    """Find every number with a formula in the data of a command."""
    if isinstance(value, Calculation):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _numbers(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _numbers(item)


def written(value: Any, notation: Notation) -> Any:
    """Return the data of a command with every formula as text."""
    if isinstance(value, Calculation):
        return write(value.formula, "mm", "deg", notation.separator)
    if isinstance(value, dict):
        return {key: written(item, notation) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [written(item, notation) for item in value]
    return value


def direction_of(step: Vector, source: ir.Source | None) -> list[float]:
    """Return the direction of a step, which must stay the same.

    ---
    rules: [PARAMETER-05]
    """
    if not any(isinstance(part, Calculation) for part in step):
        return list(step)
    if sum(1 for part in step if isinstance(part, Calculation) or part) > 1:
        raise NotSupportedError(
            f"{source}: The direction of these copies would change with a parameter. "
            "Let only a step along one axis follow a parameter."
        )
    return [
        0.0 if not isinstance(part, Calculation) else -1.0 if part < 0 else 1.0
        for part in step
    ]


def drift(about: Vector, factors: Vector) -> Vector | None:
    """Return how far a solid still has to go after it was scaled, if anywhere.

    A program scales about a point of only numbers. So it first leaves out what follows
    parameters, and moves the solid afterwards.
    """
    _, moving = split(about)
    if moving is None:
        return None
    return tuple(
        far * (1 - factor) for far, factor in zip(moving, factors, strict=True)
    )


def split(origin: Vector) -> tuple[Vector, Vector | None]:
    """Split a place in plain numbers and in what follows parameters, if anything."""
    if not any(isinstance(one, Calculation) for one in origin):
        return origin, None
    fixed = tuple(0.0 if isinstance(one, Calculation) else one for one in origin)
    moving = tuple(one if isinstance(one, Calculation) else 0.0 for one in origin)
    return fixed, moving
