"""Place a component twice, and change one of the two from the outside.

---
id: PROBE-COMPONENT-02
question: Can one part have more places, and what happens when we change one of them?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. A change in the component shows at every place, and "instances" measures all of
  them. A change from the outside is refused. A component as the tool of a cut stays.
  A new design has an empty Component1. A second component cannot have the same name,
  Root is taken by the design, and C0 is read as the id of the design.
---
"""

import os

from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError

EXPECTED = {
    "a new design": ["Component1:1"],
    "two places": [1000.0, 1000.0],
    "changed in the component": [500.0, 500.0],
    "cut from the outside": "refused",
    "used as a tool": [1000.0, 1000.0, 7000.0],
    "the same name again": "refused",
    "a component that is called Root": "refused",
    "a component that is called C0": "is the design",
}


def observe():
    connection = Connection(os.environ.get("CBF_MITCAD_CLI", "mitcad-cli"))
    try:
        return {
            "a new design": _Design(connection).places(),
            "two places": _Design(connection).posts().volumes(),
            "changed in the component": _try(connection, _cut, "Post"),
            "cut from the outside": _try(connection, _cut, "C0"),
            "used as a tool": _try(connection, _use_as_tool),
            "the same name again": _try(connection, _name, "Post"),
            "a component that is called Root": _try(connection, _name, "Root"),
            "a component that is called C0": _name_c0(connection),
        }
    finally:
        connection.close()


class _Design:
    def __init__(self, connection):
        self._connection = connection
        self._document = connection.tool("document_create")["document"]

    def run(self, command, **params):
        given = {"document": self._document, "command": {"cmd": command, **params}}
        return self._connection.tool("model_command", **given)["result"]

    def ask(self, query, **params):
        given = {"document": self._document, "query": {"query": query, **params}}
        return self._connection.tool("model_query", **given)["result"]

    def places(self):
        return [one["name"] for one in self.ask("components")["occurrences"]]

    def volumes(self):
        bodies = self.ask("instances", properties=True)
        return sorted(round(body["volume"], 6) for body in bodies)

    def posts(self):
        """Place a cube of 10 twice."""
        self.run("activate_component", component="C0")
        self.run("create_component", name="Post")
        self.box("F1", 10, 0)
        self.run("activate_component", component="C0")
        where = {"translation": [50, 0, 0]}
        self.run("copy_occurrence", occurrence="Post:1", transform=where)
        return self

    def box(self, uid, size, x):
        sizes = {"length": size, "width": size, "height": size}
        shape = {"type": "box", "plane": "xy", "corner": [x, 0], **sizes}
        new = {"operation": "new_body", "participants": []}
        self.run("add_feature", uid=uid, **{"def": {**shape, **new}})

    def cut(self, uid, target, tool, keep):
        given = {"target": target, "tools": [tool], "keep_tools": keep}
        shape = {"type": "combine", "operation": "cut", "new_component": False}
        self.run("add_feature", uid=uid, **{"def": {**shape, **given}})


def _try(connection, change, *options):
    """Change something in a design with two posts, and measure everything."""
    design = _Design(connection).posts()
    try:
        change(design, *options)
    except BackendError:
        return "refused"
    return design.volumes()


def _cut(design, active):
    """Cut the cube in half, from inside the component or from the design."""
    design.run("activate_component", component=active)
    design.box("F2", 10, 5)
    design.cut("F3", "F1.b0", "F2.b0", keep=False)


def _use_as_tool(design):
    design.box("F2", 20, 0)
    tool = {"body": "F1.b0", "occurrence": "O2"}
    design.cut("F3", "F2.b0", tool, keep=True)


def _name(design, name):
    design.run("create_component", name=name)


def _name_c0(connection):
    design = _Design(connection)
    made = design.run("create_component", name="C0")["component"]
    found = design.run("activate_component", component="C0")["component"]
    return "is the component" if found == made else "is the design"
