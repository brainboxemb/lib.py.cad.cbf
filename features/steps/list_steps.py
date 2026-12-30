"""Steps that list the files of a model.

---
architecture: [ARCH-IMPORT-01]
"""

from behave import then, when
from expect import check
from model_steps import given_file, models

from cbf.forge import Forge


@when("I list the files of {name} with")
def list_model(context, name):
    given_file(context, name)
    context.files = Forge().list_files(models(context) / name)


def _name(context, path):
    folder = models(context).resolve()
    return path.relative_to(folder).as_posix() if path else ""


@then("the list is")
def the_list_is(context):
    actual = [
        {
            "file": _name(context, file.path),
            "project": _name(context, file.project),
            "imports": ", ".join(
                f"{one.line} {_name(context, one.path)}" for one in file.imports
            ),
        }
        for file in context.files
    ]
    expected = [row.as_dict() for row in context.table]
    check(actual == expected, expected, actual)


def _import(context, line):
    return next(one for one in context.files[0].imports if one.line == line)


@then('the import on line {line:d} says "{message}"')
def import_says(context, line, message):
    one = _import(context, line)
    check(one.path is None and message in one.problem, message, one)


@then("the import on line {line:d} is {name}")
def import_is(context, line, name):
    one = _import(context, line)
    check(_name(context, one.path) == name and not one.problem, name, one)


@then('{name} has the problem "{message}"')
def file_has_problem(context, name, message):
    problems = {_name(context, file.path): file.problem for file in context.files}
    check(problems[name] == message, message, problems)
