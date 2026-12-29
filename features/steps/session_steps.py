"""Steps for a CAD program that is already open on this computer.

---
rules: [OPEN-01]
"""

import os
import sys
from pathlib import Path

from batches import programs
from behave import then
from expect import calculate, check, close

from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError
from cbf.forge import Forge


def _open_solidcraft():
    """Connect to the window that was opened last, and open a new design in it.

    SolidCraft writes its port, and a secret for that port, in a folder of the user.
    """
    import solidcraft

    folder = _control_folder()
    check(folder.is_dir(), "an open SolidCraft", f"no {folder}; open SolidCraft first")
    port = (folder / "current.port").read_text("utf-8").strip()
    token = (folder / f"{port}.token").read_text("utf-8").strip()
    session = solidcraft.connect(f"127.0.0.1:{port}", token)
    session.call_command(id="file.new", params={"new_tab": True})
    return session


def _control_folder():
    if given := os.environ.get("SOLIDCRAFT_CONTROL_DIR"):
        return Path(given)
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"], "SolidCraft", "control")
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/SolidCraft/control"
    data = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(data, "solidcraft", "control")


def _open_mitcad():
    program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
    session = Connection(program, "--connect")
    session.tool("document_new")
    return session


def _volume_in_mitcad(session):
    query = {"query": "bodies", "properties": True}
    bodies = session.tool("model_query", query=query)["result"]
    return sum(body["volume"] for body in bodies)


_OPEN = {"SolidCraft": _open_solidcraft, "MitCad": _open_mitcad}
_VOLUME = {
    "SolidCraft": lambda session: session.measure()["total"]["volume_mm3"],
    "MitCad": _volume_in_mitcad,
}


@then("CBF builds a solid of {formula} mm3 in a new design of every open program")
def build_in_open_program(context, formula):
    expected = calculate(formula)
    context.sessions = {}
    for program in programs(context):
        name = program.__name__
        session = context.sessions[name] = _OPEN[name]()
        context.add_cleanup(session.close)
        with Forge(program(session=session)) as forge:
            forge.build(context.model)
        actual = _VOLUME[name](session)
        check(close(actual, expected), expected, actual, name)


@then("CBF refuses to build in that design again")
def refuse_used_design(context):
    for program in programs(context):
        name = program.__name__
        try:
            with Forge(program(session=context.sessions[name])) as forge:
                forge.build(context.model)
            actual = "no refusal"
        except BackendError as error:
            actual = str(error)
        check("is not new" in actual, "is not new", actual, name)
