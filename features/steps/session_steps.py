"""Steps that give CBF a CAD program that is already open.

They start their own programs, because the other scenarios share one of CBF.

---
rules: [OPEN-01, OPEN-02]
"""

import os
from contextlib import closing

from batches import programs
from behave import then
from expect import calculate, check, close

from cbf import Box
from cbf.backends import MitCad, SolidCraft
from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError
from cbf.forge import Forge


class OpenSolidCraft:
    """A SolidCraft of the caller, with a new design."""

    backend = SolidCraft
    work = {
        "a box": [("solid.box", {"length": 10, "width": 10, "height": 10})],
        "only another unit": [("document.units", {"units": "in"})],
    }
    undo = ("edit.undo", {})

    def __init__(self):
        import solidcraft

        self.session = solidcraft.headless()

    def close(self):
        self.session.close()

    def run(self, name, params):
        self.session.call_command(id=name, params=params)

    def state(self):
        return self.session.call_command(id="document.inspect", params={})

    def volume(self):
        return self.session.measure()["total"]["volume_mm3"]


class OpenMitCad:
    """A MitCAD of the caller, with a new design."""

    backend = MitCad
    work = {
        "a box": [
            (command.name, command.params)
            for command in MitCad().translate(Box(10, 10, 10).node)
        ],
        "only another unit": [("set_units", {"length": "in"})],
    }
    undo = ("undo", {})

    def __init__(self):
        self.session = Connection(os.environ.get("CBF_MITCAD_CLI", "mitcad-cli"))
        self._document = self.session.tool("document_create")["document"]

    def close(self):
        self.session.close()

    def run(self, name, params):
        command = [{"cmd": name, **params}]
        self.session.tool("model_command", document=self._document, command=command)

    def state(self):
        return self._ask(query="document")

    def volume(self):
        bodies = self._ask(query="bodies", properties=True)
        return sum(body["volume"] for body in bodies)

    def _ask(self, **query):
        answer = self.session.tool("model_query", document=self._document, query=query)
        return answer["result"]


def _open_programs(context):
    """Return the programs to try; none when this run only collects models."""
    if hasattr(context, "jobs"):
        return []
    return [
        one for one in (OpenSolidCraft, OpenMitCad) if one.backend in programs(context)
    ]


@then("CBF builds a solid of {formula} mm3 in every open program")
def build_in_open_design(context, formula):
    expected = calculate(formula)
    for program in _open_programs(context):
        with closing(program()) as opened:
            with Forge(program.backend(session=opened.session)) as forge:
                forge.build(context.model)
            actual = opened.volume()
        check(close(actual, expected), expected, actual, program.backend.__name__)


@then("CBF refuses an open design with {work} in every program")
def refuse_open_design(context, work):
    for program in _open_programs(context):
        with closing(program()) as opened:
            what, undone, _ = work.partition(" that was undone")
            for name, params in program.work[what] + [program.undo] * bool(undone):
                opened.run(name, params)
            before = opened.state()
            try:
                with Forge(program.backend(session=opened.session)) as forge:
                    forge.build(context.model)
                actual = "no refusal"
            except BackendError as error:
                actual = str(error)
            after = opened.state()
        name = program.backend.__name__
        check("is not new" in actual, "is not new", actual, name)
        check(after == before, before, after, name)
