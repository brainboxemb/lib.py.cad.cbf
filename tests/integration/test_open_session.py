"""SolidCraft builds in a session of the caller, here a stub, and does not close it.

---
api: [API-SOLIDCRAFT]
architecture: [ARCH-BACKEND-01]
"""

import sys

import pytest

from cbf import ir
from cbf.backends import SolidCraft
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


def test_saving_is_left_to_the_caller(tmp_path):
    """Checks that saving gives a clear error. CBF does not know in which folder a
    SolidCraft of someone else may write.

    ---
    given: save the design of a session that the caller gave.
    expect: an error that says who can save it, and no command.
    """
    session = StubSession()

    with (
        pytest.raises(NotSupportedError, match="with the session that you gave"),
        Forge(SolidCraft(session=session)) as forge,
    ):
        forge.save(tmp_path / "plate.sc")

    assert session.commands == []
