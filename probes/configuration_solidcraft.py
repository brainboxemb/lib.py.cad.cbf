"""Let the user choose between sizes in SolidCraft.

---
id: PROBE-CONFIGURATION-01
question: How does a design get configurations, and what can be in them?
program: solidcraft
version: 0.77.0
conclusion: >-
  The first row is Default and has the values of the design; it can get another name and
  another place. A cell can be a formula. After a change by hand the table is the same,
  and it no longer matches. A name has at most 128 characters.
---
"""

from cbf.backends import Command, SolidCraft
from cbf.errors import BackendError

EXPECTED = {
    "first row": ["Default"],
    "rows after a move": ["1", "Normal", "2"],
    "volumes": {"1": 3000, "Normal": 4000, "2": 6000},
    "matches after a change by hand": False,
    "volume after choosing again": 4000,
    "name of 129 characters": "refused",
}


def observe():
    with SolidCraft() as cad:
        _run(cad, "parameters.add", name="size", expression="20 mm", unit="mm")
        _run(cad, "parameters.add", name="width", expression="size", unit="mm")
        sizes = {"length": "size", "width": "width", "height": 10}
        made = {"corner": [0, 0, 0], "operation": "new", "body_name": "Body1"}
        _run(cad, "solid.box", **sizes, **made)
        _run(cad, "config.configure", params=["size", "width"])
        first = _rows(cad)
        _run(cad, "config.row", name="Default", rename="Normal")
        small = {"size": "30 mm", "width": "size / 3"}
        _run(cad, "config.row", name="1", values=small)
        _run(cad, "config.row", name="2", values={"size": "30 mm", "width": "20 mm"})
        _run(cad, "config.row", name="Normal", index=1)
        rows = _rows(cad)
        volumes = {name: _volume(cad, name) for name in rows}
        _run(cad, "config.activate", row="Normal")
        _run(cad, "parameters.change", name="size", expression="70 mm")
        return {
            "first row": first,
            "rows after a move": rows,
            "volumes": volumes,
            "matches after a change by hand": _table(cad)["matches"],
            "volume after choosing again": _volume(cad, "Normal"),
            "name of 129 characters": _add(cad, "a" * 129),
        }


def _run(cad, command, **params):
    cad.send([Command(command, params)])


def _table(cad):
    return cad._open().call_command(id="config.table", params={})


def _rows(cad):
    return [row["name"] for row in _table(cad)["rows"]]


def _volume(cad, name):
    _run(cad, "config.activate", row=name)
    (solid,) = cad.measure()
    return round(solid.volume)


def _add(cad, name):
    try:
        _run(cad, "config.row", name=name)
    except BackendError:
        return "refused"
    return "accepted"
