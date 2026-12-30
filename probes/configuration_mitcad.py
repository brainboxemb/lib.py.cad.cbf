"""Let the user choose between sizes in MitCAD.

---
id: PROBE-CONFIGURATION-02
question: How does a design get configurations, and what can be in them?
program: mitcad
version: 0.98.0
conclusion: >-
  A closed table without options can set every parameter, also to a formula. The rows
  keep their order. After a change by hand the table is the same, and no row is the
  current one.
---
"""

from cbf.backends import Command, MitCad

EXPECTED = {
    "rows": ["1", "Normal", "2"],
    "volumes": {"1": 3000, "Normal": 4000, "2": 6000},
    "row after a change by hand": None,
    "volume after choosing again": 4000,
}

_ROWS = {
    "1": {"size": "30 mm", "width": "size / 3"},
    "Normal": {"size": "20 mm", "width": "size"},
    "2": {"size": "30 mm", "width": "20 mm"},
}


def observe():
    with MitCad() as cad:
        run = cad.design.run
        for name, value in _ROWS["Normal"].items():
            new = {"name": name, "value": value, "unit": "mm"}
            run(Command("add_parameter", new))
        run(Command("add_feature", {"uid": "F1", "def": _box()}))
        rows = [{"name": name, "values": values} for name, values in _ROWS.items()]
        table = {"closed": True, "parameters": ["size", "width"], "rows": rows}
        table["default"] = "Normal"
        run(Command("set_configurations", {"configurations": table}))
        made = cad.design.query("configurations")["configurations"]["rows"]
        volumes = {name: _volume(cad, name) for name in _ROWS}
        _choose(cad, "Normal")
        run(Command("set_parameter", {"name": "size", "value": "70 mm"}))
        return {
            "rows": [row["name"] for row in made],
            "volumes": volumes,
            "row after a change by hand": cad.design.query("configurations")["current"],
            "volume after choosing again": _volume(cad, "Normal"),
        }


def _box():
    plane = {"origin": [0, 0, 0], "normal": [0, 0, 1], "x_axis": [1, 0, 0]}
    size = {"length": "size", "width": "width", "height": 10, "symmetric": False}
    made = {"operation": "new_body", "participants": []}
    return {"type": "box", "plane": plane, "corner": [0, 0], **size, **made}


def _volume(cad, name):
    _choose(cad, name)
    (solid,) = cad.measure()
    return round(solid.volume)


def _choose(cad, name):
    cad.design.run(Command("apply_configuration", {"name": name}))
