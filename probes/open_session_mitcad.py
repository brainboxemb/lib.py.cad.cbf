"""Recognize a design that is not new, in a session that was already open.

---
id: PROBE-OPEN-02
question: How do we see that a design holds nothing yet?
program: mitcad
version: 0.98.0
conclusion: >-
  A new design has no path, is not modified and has nothing to redo. Every other design
  has at least one of these. An open window gives the same answers, and also says which
  design is active.
---
"""

import os

from cbf.backends.mitcad.connection import Connection

INCHES = {"cmd": "set_units", "length": "in"}
PARAMETER = {"cmd": "add_parameter", "name": "w", "expression": "5 mm"}
EXPECTED = {
    "new": "nothing",
    "in inches": "modified",
    "only a parameter": "modified",
    "undone": "redo",
    "saved": "path",
}


def observe():
    connection = Connection(os.environ.get("CBF_MITCAD_CLI", "mitcad-cli"))
    try:
        return {
            "new": _signs(connection),
            "in inches": _signs(connection, INCHES),
            "only a parameter": _signs(connection, PARAMETER),
            "undone": _signs(connection, INCHES, {"cmd": "undo"}),
            "saved": _signs(connection, save=True),
        }
    finally:
        connection.close()


def _signs(connection, *commands, save=False):
    """Make a design, and name what shows that it is not new."""
    document = connection.tool("document_create")["document"]
    for command in commands:
        connection.tool("model_command", document=document, command=command)
    if save:
        connection.tool("document_save", document=document, path="empty.mitcad")
    (design,) = connection.tool("document_list")["documents"]
    connection.tool("document_close", document=document, discard=True)
    signs = {"path": design["path"], **design["state"]}
    found = [name for name in ("path", "modified", "redo") if signs[name]]
    return ", ".join(found) or "nothing"
