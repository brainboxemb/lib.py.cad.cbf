"""Steps that build a model in another unit.

They start their own programs, because the other scenarios share one in millimeters.

---
rules: [UNITS-01, UNITS-02]
"""

import tempfile
from pathlib import Path

from batches import programs
from behave import then
from expect import calculate, check, close
from save_steps import READERS

from cbf.backends import BACKENDS
from cbf.errors import NotSupportedError
from cbf.forge import Forge


@then("in {units} every backend saves {factor} times the volume and measures the same")
def build_in_units(context, units, factor):
    if hasattr(context, "jobs"):  # This run only collects models.
        return
    for program in programs(context):
        name = program.__name__
        plain, plain_volume = _build(program(), context.model)
        found, volume = _build(program(units), context.model)
        expected = plain_volume * calculate(factor)
        check(close(volume / expected, 1), expected, volume, name)
        for one, other in zip(plain, found, strict=True):
            numbers = zip(_numbers(one), _numbers(other), strict=True)
            check(all(close(a, b) for a, b in numbers), one, other, name)


def _build(backend, model):
    """Return what CBF measures, and the volume that the saved design holds."""
    with Forge(backend) as forge, tempfile.TemporaryDirectory() as folder:
        forge.build(model)
        path = Path(folder, "design" + backend.design_ending)
        forge.save(path)
        return forge.measure(), READERS[type(backend).__name__](path)


def _numbers(solid):
    return (solid.volume, *solid.minimum, *solid.maximum)


@then("every backend refuses the unit {units}")
def refuse_units(context, units):
    for name, program in BACKENDS.items():
        try:
            program(units)
            actual = "no refusal"
        except NotSupportedError as error:
            actual = str(error)
        expected = f"units must be mm, cm, m, in, ft, got {units!r}."
        check(actual == expected, expected, actual, name)
