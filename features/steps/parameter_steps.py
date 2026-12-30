"""Steps that change a parameter in the CAD program itself.

They start their own programs, because the other scenarios only build and measure.

---
rules: [PARAMETER-01]
"""

import yaml
from batches import programs
from behave import step, then
from expect import check

from cbf.backends import BACKENDS, Command, MitCad
from cbf.errors import CbfError

_CHANGE = {
    "SolidCraft": ("parameters.change", "expression"),
    "MitCad": ("set_parameter", "value"),
}
"""The command that changes a parameter, and what it calls the new formula."""


@then("in every program there is {count:d} solid")
def measure_as_built(context, count):
    _measure(context, "", count)


@then("with {changes} in every program there is {count:d} solid")
@then("with {changes} in every program there are {count:d} solids")
def measure_changed(context, changes, count):
    _measure(context, changes, count)


def _measure(context, changes, count):
    if hasattr(context, "jobs"):  # This run only collects models.
        return
    context.measured = {}
    for program in programs(context):
        name = program.__name__
        with program() as backend:
            backend.clear()
            backend.send(backend.translate(context.model))
            for change in filter(None, changes.split(", ")):
                _change(backend, *change.split(" = "))
            context.measured[name] = solids = backend.measure()
        check(len(solids) == count, count, len(solids), name)


def _change(backend, name, value):
    command, key = _CHANGE[type(backend).__name__]
    change = Command(command, {"name": name, key: value})
    if isinstance(backend, MitCad):
        backend.design.run(change)
    else:
        backend.send([change])


@step("every design gets the parameters")
def get_parameters(context):
    _compare_parameters(context, "mm")


@step("in inches every design gets the parameters")
def get_parameters_in_inches(context):
    _compare_parameters(context, "in")


def _compare_parameters(context, units):
    expected = list(yaml.safe_load(context.text).items())
    for name, program in BACKENDS.items():
        found = [
            (command.params["name"], command.params[_CHANGE[program.__name__][1]])
            for command in program(units).translate(context.model)
            if command.name in ("parameters.add", "add_parameter")
        ]
        check(found == expected, expected, found, name)


@then('the file cannot be translated because "{message}"')
def refuse_to_translate(context, message):
    for name, program in BACKENDS.items():
        actual = context.refusal
        try:
            program().translate(context.model)
        except CbfError as error:
            actual = str(error)
        check(message in actual, message, actual, name)
