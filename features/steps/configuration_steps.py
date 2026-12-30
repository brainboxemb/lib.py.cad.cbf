"""Steps that choose a configuration in the CAD program itself.

They start their own programs, because the other scenarios only build and measure.

---
rules: [CONFIGURATION-01, CONFIGURATION-03]
"""

from batches import programs, results
from behave import then
from expect import check

from cbf.forge import Forge


@then("with configuration {name} every program has {count:d} solid")
def measure_configuration(context, name, count):
    if hasattr(context, "jobs"):  # This run only collects models.
        return
    context.measured = {}
    for program in programs(context):
        backend = program()
        with Forge(backend) as forge:
            forge.build(context.model)
            backend.activate(name)
            solids = forge.measure()
        context.measured[program.__name__] = solids
        check(len(solids) == count, count, len(solids), program.__name__)


@then('no program can build it because "{message}"')
def refuse_to_build(context, message):
    for name, result in results(context, may_fail=True).items():
        check(message in result.problem, message, result.problem, name)
