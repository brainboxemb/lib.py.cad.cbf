"""Steps that look at the commands for a CAD program, without starting it.

---
architecture: [ARCH-BACKEND-01]
"""

from pathlib import Path

import yaml
from behave import step
from expect import check

from cbf.backends import MitCad, SolidCraft
from cbf.errors import CbfError, NotSupportedError


def solidcraft(context):
    return SolidCraft().translate(context.model)


def mitcad(context):
    return MitCad().translate(context.model)


@step("SolidCraft receives")
def solidcraft_receives(context):
    expected = [(name, params) for name, params in _lines(context.text)]
    actual = [(item.name, item.params) for item in solidcraft(context)]
    check(actual == expected, expected, actual, "SolidCraft")


@step("MitCAD receives")
def mitcad_receives(context):
    expected = [{"uid": uid, "def": params} for uid, params in _lines(context.text)]
    actual = [item.params for item in mitcad(context)]
    check(actual == expected, expected, actual, "MitCAD")


def _lines(text):
    return yaml.safe_load(text).items()


@step("SolidCraft uses {names}")
def solidcraft_uses(context, names):
    actual = ", ".join(item.name for item in solidcraft(context))
    check(actual == names, names, actual, "SolidCraft")


@step("MitCAD uses {names}")
def mitcad_uses(context, names):
    actual = ", ".join(_mitcad_name(item) for item in mitcad(context))
    check(actual == names, names, actual, "MitCAD")


@step('it cannot be translated because "{reason}"')
def not_translated(context, reason):
    for backend in (SolidCraft(), MitCad()):
        actual = "no refusal"
        try:
            backend.translate(context.model)
        except CbfError as error:
            actual = str(error)
        check(reason in actual, reason, actual)


def _mitcad_name(command):
    """Name a feature by its type; a curve on a sketch is a command of its own."""
    return command.params.get("def", {}).get("type", command.name)


@step('the reason for {name} is "{reason}"')
def command_reason(context, name, reason):
    actual = [item.reason for item in solidcraft(context) if item.name == name]
    check(actual == [reason], [reason], actual, "SolidCraft")


@step("SolidCraft refuses to save {file} because {reason}")
def solidcraft_refuses_file(context, file, reason):
    _refuse_file(SolidCraft(), file, reason)


@step("MitCAD refuses to save {file} because {reason}")
def mitcad_refuses_file(context, file, reason):
    _refuse_file(MitCad(), file, reason)


def _refuse_file(backend, file, reason):
    """The kind of file is checked first, so no program has to start."""
    try:
        backend.save(Path(file))
        actual = "no refusal"
    except NotSupportedError as error:
        actual = str(error)
    expected = reason.removeprefix("it ")
    check(expected in actual, expected, actual, type(backend).__name__)
