"""Steps for the output tasks, with branches in memory instead of Git.

---
architecture: [ARCH-OUT-01]
"""

import re
import tempfile
from pathlib import Path

from behave import given, step, then

from tools.gallery.page import Example
from tools.output import tasks


class MemoryBranches:
    """The stub for Git: a dictionary of branches."""

    def __init__(self):
        self.files = {}

    def names(self, prefix):
        return [name for name in self.files if name.startswith(prefix)]

    def read(self, name):
        return self.files[name]

    def write(self, name, files, message):
        self.files[name] = dict(files)


def branches(context):
    if not hasattr(context, "branches"):
        context.branches = MemoryBranches()
    return context.branches


def make(context, target, title, problem=""):
    solid = {"volume": 1, "minimum": [0, 0, 0], "maximum": [1, 1, 1]}
    result = {"commands": [], "solids": [solid], "problem": problem}
    examples = [
        Example(
            "solid/chosen", title, "", {"solidcraft": result}, {"model.json": b"{}"}
        ),
        Example("solid/other", "cube", "", {}),
    ]
    attempt(context, lambda: _make(context, examples, target))


def _make(context, examples, target):
    context.target = tasks.target(target)
    context.output = tasks.make(examples, context.target, "abc1234", "")


def attempt(context, action):
    context.refused = ""
    try:
        action()
    except tasks.OutputError as error:
        context.refused = str(error)


@given("the output of {target} with the example {title}")
def output(context, target, title):
    title, _, problem = title.partition(" that failed with ")
    make(context, target, title, problem.strip('"'))


@given("a pull request with a link {place} to another file")
def checkout_with_link(context, place):
    with tempfile.TemporaryDirectory() as folder:
        link = Path(folder, place)
        link.parent.mkdir(parents=True)
        link.symlink_to(__file__)
        attempt(context, lambda: tasks.refuse_links(Path(folder)))


@given("written output of {targets}")
def written(context, targets):
    for target in re.split(r", | and ", targets):
        make(context, target, "plate")
        tasks.write(branches(context), context.target, context.output)


@given("the branch {name} with the file {path}")
def branch_with_file(context, name, path):
    branches(context).files[name] = {path: b""}


@step("the branch {name} is deleted")
def delete_branch(context, name):
    del branches(context).files[name]


@step("the output is written")
def write(context):
    tasks.write(branches(context), context.target, context.output)


@step("I publish")
def publish(context):
    attempt(context, lambda: tasks.publish(branches(context)))


@then("the branch {name} has the files {paths}")
def branch_files(context, name, paths):
    actual = sorted(branches(context).files[name])
    assert actual == sorted(paths.split(", ")), actual


@then("no other branch exists")
def one_branch(context):
    assert len(branches(context).files) == 1, list(branches(context).files)


@then('the output is refused because "{reason}"')
def refused(context, reason):
    assert reason in context.refused, context.refused


@then("the page on {name} does not show {text}")
def page_does_not_show(context, name, text):
    assert text not in branches(context).files[name]["index.html"].decode()


@then("the page on {name} shows {text}")
def page_shows(context, name, text):
    page = branches(context).files[name]["index.html"].decode()
    assert text in page, page


@then("the overview lists {names} in that order")
def overview(context, names):
    page = branches(context).files["gh-pages"]["index.html"].decode()
    actual = re.findall(r"href='([^'/]+)/'", page)
    assert actual == names.split(", "), actual
