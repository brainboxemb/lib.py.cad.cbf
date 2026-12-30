"""Place a component twice, and change one of the two from the outside.

---
id: PROBE-COMPONENT-01
question: Can one part have more places, and what happens when we change one of them?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes. A change in the component shows at every place. A cut at one place from the
  outside makes a separate part of that place, and a fillet changes every place. A
  component as the tool of a cut stays. Two components can have the same name, and root
  is the design itself.
---
"""

import solidcraft

EXPECTED = {
    "two places": [1000.0, 1000.0],
    "changed in the component": [500.0, 500.0],
    "cut from the outside": [500.0, 1000.0],
    "rounded from the outside": "both changed",
    "used as a tool": [1000.0, 1000.0, 7000.0],
    "the same name again": "accepted",
    "a component that is called Root": "is the design",
}


def observe():
    with solidcraft.headless() as session:
        return {
            "two places": _volumes(session),
            "changed in the component": _volumes(session, _cut, "Post"),
            "cut from the outside": _volumes(session, _cut, "root"),
            "rounded from the outside": _round(session),
            "used as a tool": _volumes(session, _use_as_tool),
            "the same name again": _name_twice(session),
            "a component that is called Root": _name_root(session),
        }


def _volumes(session, change=None, *options):
    """Place a cube of 10 twice, change something, and measure everything."""
    _run(session, "file.new")
    _run(session, "component.create", name="Post")
    _box(session, "Cube", 10, [0, 0, 0])
    _run(session, "component.activate", component="root")
    _run(session, "occurrence.copy", component="Post", translate=[50, 0, 0])
    if change:
        change(session, *options)
    return sorted(round(one["volume_mm3"], 6) for one in session.measure()["bodies"])


def _cut(session, active):
    """Cut the cube in half, from inside the component or from the design."""
    _run(session, "component.activate", component=active)
    _box(session, "Tool", 10, [5, 0, 0])
    _combine(session, "Cube", "Tool", keep=False)


def _round(session):
    volumes = _volumes(session, _fillet)
    is_same = volumes[0] == volumes[1] < 1000
    return "both changed" if is_same else volumes


def _fillet(session):
    edges = [{"body": "Cube", "index": 0}]
    _run(session, "solid.fillet", body="Cube", edges=edges, radius=1)


def _use_as_tool(session):
    _box(session, "Plate", 20, [0, 0, 0])
    _combine(session, "Plate", "Cube", keep=True)


def _name_twice(session):
    _volumes(session)
    _run(session, "component.create", name="Post")
    return "accepted"


def _name_root(session):
    _run(session, "file.new")
    _run(session, "component.create", name="Root")
    active = _run(session, "component.activate", component="Root")["active"]
    return "is the design" if active == 0 else "is the component"


def _box(session, name, size, corner):
    sizes = {"length": size, "width": size, "height": size}
    options = {"corner": corner, "operation": "new", "body_name": name}
    _run(session, "solid.box", **sizes, **options)


def _combine(session, target, tool, keep):
    options = {"operation": "cut", "keep_tools": keep}
    _run(session, "solid.combine", target=target, tools=[tool], **options)


def _run(session, command, **params):
    return session.call_command(id=command, params=params)
