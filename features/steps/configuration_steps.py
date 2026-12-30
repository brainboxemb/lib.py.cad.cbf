"""Steps that choose a configuration in the CAD program itself.

They start their own programs, because the other scenarios only build and measure.

---
rules: [CONFIGURATION-01]
"""

from batches import programs
from behave import then
from expect import check

from cbf.backends import Command, MitCad


@then("with configuration {name} every program has {count:d} solid")
def measure_configuration(context, name, count):
    if hasattr(context, "jobs"):  # This run only collects models.
        return
    context.measured = {}
    for program in programs(context):
        with program() as backend:
            backend.clear()
            backend.send(backend.translate(context.model))
            _choose(backend, name)
            solids = backend.measure()
        context.measured[program.__name__] = solids
        check(len(solids) == count, count, len(solids), program.__name__)


def _choose(backend, name):
    if isinstance(backend, MitCad):
        backend.design.run(Command("apply_configuration", {"name": name}))
    else:
        backend.send([Command("config.activate", {"row": name})])
