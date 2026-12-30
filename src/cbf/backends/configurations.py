"""Make one design with a table of configurations.

---
architecture: [ARCH-CONFIGURATION-01]
complexity: medium
reason: Making the table and comparing its rows look at the same commands.
"""

from collections.abc import Callable
from dataclasses import dataclass, fields, is_dataclass
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.parameters import (
    Notation,
    Start,
    definition,
    make_parameters,
    parameters_in,
    with_formulas,
    with_parameters,
    written,
)
from cbf.errors import InvalidModelError, NotSupportedError
from cbf.ir.formulas import Named


@dataclass(frozen=True)
class Table:
    """Which formula every parameter has in every configuration."""

    columns: tuple[str, ...]
    """The parameters that differ, or to which the author gave a value somewhere."""
    rows: dict[str, dict[str, str]]
    active: str
    source: ir.Source
    """The line that made the table, for a message about it."""


def translate_each(
    node: ir.Node,
    commands_of: Callable[[ir.Node], list[Command]],
    units: str,
    notation: Notation,
    configure: Callable[[Table], list[Command]],
) -> list[Command]:
    """Return the commands for a model, with its parameters and configurations.

    ---
    rules: [CONFIGURATION-01, CONFIGURATION-03]
    architecture: [ARCH-CONFIGURATION-01]
    """
    if not isinstance(node, ir.Configurations):
        return with_parameters(commands_of(node), units, notation)
    commands = commands_of(node.active.child)
    used = {one.name for one in parameters_in(commands)}
    for row in node.rows:
        if row.name != node.active.name:
            others = commands_of(row.child)
            _refuse_other_shape(node, row, commands, others, notation)
            used |= {one.name for one in parameters_in(others)}
    _refuse_unused(node, used)
    # A configuration can give a number to what is a formula in another one. So a
    # parameter can be needed that nothing in the active configuration follows.
    parameters = [one for one in node.active.parameters if one.name in used]
    parameters.sort(key=lambda one: one.number)
    return [
        *make_parameters(parameters, units, notation),
        *with_formulas(commands, notation),
        *configure(_table(node, parameters, units, notation)),
    ]


def _table(
    node: ir.Configurations, parameters: list[Named], units: str, notation: Notation
) -> Table:
    rows = {
        row.name: {one.name: definition(one, units, notation) for one in row.parameters}
        for row in node.rows
    }
    given = {name for row in node.rows for name in row.given}
    columns = tuple(
        one.name
        for one in parameters
        if one.name in given or len({row[one.name] for row in rows.values()}) > 1
    )
    chosen = {
        name: {column: row[column] for column in columns} for name, row in rows.items()
    }
    return Table(columns, chosen, node.active.name, node.source)


def _refuse_unused(node: ir.Configurations, used: set[str]) -> None:
    """Refuse a value that would change nothing.

    ---
    rules: [CONFIGURATION-02]
    """
    for row in node.rows:
        for name in row.given:
            if name not in used:
                raise InvalidModelError(
                    f"{node.source}: Configuration {row.name!r} gives {name} a value, "
                    f"and nothing in the model follows {name}."
                )


def _refuse_other_shape(
    node: ir.Configurations,
    row: ir.Configuration,
    commands: list[Command],
    others: list[Command],
    notation: Notation,
) -> None:
    """Refuse a configuration that is more than other values for the parameters.

    The design has the formulas of one configuration. When the model file gives the same
    formulas with the values of another one, the program calculates the same as CBF.

    ---
    rules: [CONFIGURATION-03]
    """
    pairs = zip(commands, others, strict=False)
    found = next(
        (
            one
            for one, other in pairs
            if _comparable(one, notation) != _comparable(other, notation)
        ),
        None,
    )
    if found is None and len(commands) == len(others):
        return
    longest = max(commands, others, key=len)
    place = (found or longest[min(len(commands), len(others))]).place
    raise NotSupportedError(
        f"{place or f'{node.source}: '}In configuration {row.name!r} this is another "
        f"shape than in {node.active.name!r}, and not only another size. A CAD program "
        "cannot switch between them. Look for cadmath.value of a parameter that a "
        "configuration changes."
    )


def _comparable(command: Command, notation: Notation) -> Any:
    return command.name, _formulas_in(command.params, notation)


def _formulas_in(value: Any, notation: Notation) -> Any:
    """Return data in which only formulas count, and not the value of this moment."""
    if isinstance(value, Start):
        return Start.__name__
    if isinstance(value, dict):
        return {key: _formulas_in(item, notation) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [_formulas_in(item, notation) for item in value]
    if is_dataclass(value) and not isinstance(value, type):
        parts = [getattr(value, one.name) for one in fields(value) if one.compare]
        return [type(value).__name__, *(_formulas_in(one, notation) for one in parts)]
    return written(value, notation)
