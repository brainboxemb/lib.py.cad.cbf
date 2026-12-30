"""Build a model with configurations, and check every one of them.

---
architecture: [ARCH-CONFIGURATION-01]
"""

import math

from cbf import ir
from cbf.backends.base import Backend, Measurement
from cbf.errors import BackendError

_VOLUME = 1e-5
"""How much of a volume may differ. A program rounds a little when it calculates."""
_PLACE = 1e-3
"""How far the outside of a solid may differ, in the unit of the model."""


def build_each(backend: Backend, model: ir.Configurations) -> None:
    """Build the design, and compare each configuration with a model of its own.

    A design that someone has open stays as it is: there we only let the program choose
    each configuration, and it says when one fails.

    ---
    rules: [CONFIGURATION-03]
    architecture: [ARCH-CONFIGURATION-01]
    """
    commands = backend.translate(model)
    others = [row for row in model.rows if row.name != model.active.name]
    expected = _measure_each(backend, others) if backend.is_own else {}
    backend.clear()
    backend.send(commands)
    for row in others:
        try:
            backend.activate(row.name)
        except BackendError as error:
            message = f"{model.source}: Configuration {row.name!r} fails: {error}"
            raise BackendError(message) from error
        if row.name in expected:
            _compare(model, row, backend.measure(), expected[row.name])
    if others:
        backend.activate(model.active.name)


def _measure_each(
    backend: Backend, rows: list[ir.Configuration]
) -> dict[str, list[Measurement]]:
    """Measure every configuration as a model of its own."""
    measured = {}
    for row in rows:
        backend.clear()
        backend.send(backend.translate(row.child))
        measured[row.name] = backend.measure()
    return measured


def _compare(
    model: ir.Configurations,
    row: ir.Configuration,
    found: list[Measurement],
    expected: list[Measurement],
) -> None:
    """Refuse a configuration in which the program makes something else."""
    found, expected = sorted(found, key=_order), sorted(expected, key=_order)
    if len(found) == len(expected) and all(map(_is_same, found, expected)):
        return
    raise BackendError(
        f"{model.source}: The CAD program makes another shape of configuration "
        f"{row.name!r} than CBF does: {_describe(found)} instead of "
        f"{_describe(expected)}. A step such as a fillet can keep the edges of "
        f"{model.active.name!r}, also when there are more of them in {row.name!r}."
    )


def _order(solid: Measurement) -> tuple[float, ...]:
    return tuple(round(one, 2) for one in (*solid.minimum, *solid.maximum))


def _is_same(one: Measurement, other: Measurement) -> bool:
    return math.isclose(one.volume, other.volume, rel_tol=_VOLUME) and all(
        math.isclose(first, second, abs_tol=_PLACE)
        for first, second in zip(
            one.minimum + one.maximum, other.minimum + other.maximum, strict=True
        )
    )


def _describe(solids: list[Measurement]) -> str:
    volume = sum(solid.volume for solid in solids)
    count = "1 solid" if len(solids) == 1 else f"{len(solids)} solids"
    return f"{count} with a volume of {volume:.6g}"
