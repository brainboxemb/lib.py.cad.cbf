"""A backend builds in a session of the caller, here a stub, and does not close it.

---
api: [API-SOLIDCRAFT, API-MITCAD]
architecture: [ARCH-BACKEND-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import sys

import pytest

from cbf import ir
from cbf.backends import MitCad, SolidCraft
from cbf.errors import BackendError, NotSupportedError
from cbf.forge import Forge

NEW = {"name": "Untitled", "path": None, "dirty": False, "redo": 0, "units": "mm"}


class StubSession:
    """Remember the commands, and answer with the state of the open design.

    It has no `close`, so a test fails when CBF tries to close it.
    """

    def __init__(self, **state):
        self.design = NEW | state
        self.commands = []

    def call_command(self, id, params):
        self.commands.append(id)
        return self.design if id == "document.inspect" else {"feature": 1}


def test_a_model_is_built_in_the_open_design(monkeypatch):
    """Checks that a program with its own connection can build a model in the design
    that it opened, also where the SolidCraft library is not installed.

    ---
    given: build a box in a session with a new design, without the solidcraft library.
    expect: >-
      CBF looks at the design and makes the box in it. It opens no other design, and the
      session is still open afterwards.
    """
    monkeypatch.setitem(sys.modules, "solidcraft", None)
    session = StubSession()

    with Forge(SolidCraft(session=session)) as forge:
        forge.build(ir.Box(1, 1, 1))

    assert session.commands == ["document.inspect", "solid.box"]


def test_a_new_design_gets_the_unit_of_the_model():
    """Checks that a user whose new designs are in inches gets the right sizes. A
    number in a model has no unit and means mm here, but SolidCraft reads it in the unit
    of the design. A box of 1 mm would then become a box of 1 inch.

    ---
    given: build a box in a new design in inches.
    expect: the design is set to millimeters before the box is made.
    probes: [PROBE-OPEN-01]
    """
    session = StubSession(units="in")

    with Forge(SolidCraft(session=session)) as forge:
        forge.build(ir.Box(1, 1, 1))

    assert session.commands == ["document.inspect", "document.units", "solid.box"]


@pytest.mark.parametrize("state", [{"path": "a.sc"}, {"dirty": True}, {"redo": 1}])
def test_a_design_with_work_in_it_is_left_alone(state):
    """Checks that CBF never replaces or changes work of the user. The design can be a
    saved file, have changes, or have steps that the user can still redo.

    ---
    given: build a box while the open design is not new.
    expect: an error that asks for a new design, and no command that changes anything.
    """
    session = StubSession(**state)

    with (
        pytest.raises(BackendError, match="'Untitled' is not new"),
        Forge(SolidCraft(session=session)) as forge,
    ):
        forge.build(ir.Box(1, 1, 1))

    assert session.commands == ["document.inspect"]


@pytest.mark.parametrize("backend", [SolidCraft, MitCad])
def test_saving_is_left_to_the_caller(backend, tmp_path):
    """Checks that saving gives a clear error. CBF does not know in which folder a
    CAD program of someone else may write.

    ---
    given: save the design of a session that the caller gave.
    expect: >-
      an error that says who can save it. The session here can do nothing, so CBF did
      not try.
    """
    with (
        pytest.raises(NotSupportedError, match="with the session that you gave"),
        Forge(backend(session=object())) as forge,
    ):
        forge.save(tmp_path / "plate.step")


class StubMitCad:
    """An open MitCAD with two designs. It remembers which design every call is for."""

    def __init__(self, *designs):
        self.designs = [
            {"document": name, "path": path, "active": active, "state": state}
            for name, path, active, state in designs
        ]
        self.calls = []

    def tool(self, name, document=None, **arguments):
        if name == "document_list":
            return {"documents": self.designs}
        self.calls.append((name, document))
        return {"applied": True, "result": {"made": ["F1"]}, "document": document}


UNTOUCHED = {"modified": False, "redo": None}
CHANGED = {"modified": True, "redo": None}


def test_mitcad_builds_in_the_active_design_only():
    """Checks that work in another tab stays as it is. Every command names the design,
    so the user can look at another tab during the build.

    ---
    given: >-
      build a box while one design has changes, and a new design is active.
    expect: every command is for the new design, and the session is still open.
    """
    session = StubMitCad(
        ("work", "a.mitcad", False, CHANGED), ("new", None, True, UNTOUCHED)
    )

    with Forge(MitCad(session=session)) as forge:
        forge.build(ir.Box(1, 1, 1))

    assert session.calls
    assert {document for _, document in session.calls} == {"new"}


@pytest.mark.parametrize(
    ("designs", "problem"),
    [
        ([("work", None, True, CHANGED)], "'work' is not new"),
        ([("work", "a.mitcad", True, UNTOUCHED)], "'work' is not new"),
        ([("work", None, True, {**UNTOUCHED, "redo": "Box"})], "'work' is not new"),
        ([], "no open design"),
    ],
)
def test_mitcad_without_a_new_design_is_refused(designs, problem):
    """Checks that CBF never replaces or changes work of the user, and says what to do
    when no design is open at all.

    ---
    given: build a box while the active design holds work, or while there is none.
    expect: an error that says why, and no command that changes anything.
    """
    session = StubMitCad(*designs)

    with (
        pytest.raises(BackendError, match=problem),
        Forge(MitCad(session=session)) as forge,
    ):
        forge.build(ir.Box(1, 1, 1))

    assert session.calls == []


@pytest.mark.parametrize(
    ("backend", "session", "names"),
    [
        (SolidCraft, StubSession(), ["document.inspect", "solid.box"]),
        (
            MitCad,
            StubMitCad(("new", None, True, UNTOUCHED)),
            ["document_list", "add_feature"],
        ),
    ],
)
def test_a_caller_can_read_along_in_its_own_session(backend, session, names):
    """Checks that a program with its own connection, such as one that shows the build,
    sees which messages only ask and which ones build.

    ---
    given: build a box in a session of the caller, with a function for the messages.
    expect: >-
      first a question about the open design, and then the command for the box, with the
      name that the program has for it.
    rules: [MESSAGE-01]
    """
    messages = []

    with Forge(backend(session=session, on_message=messages.append)) as forge:
        forge.build(ir.Box(1, 1, 1))

    assert messages[0].name == names[0] and not messages[0].builds
    assert names[1] in [message.name for message in messages if message.builds]
