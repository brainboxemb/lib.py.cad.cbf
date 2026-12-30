"""Give a component with another one in it a color and a material.

---
id: PROBE-MATERIAL-01
question: What gets the color and the material of a component, and which names are free?
program: solidcraft
version: 0.77.0
conclusion: >-
  A component gives its color to its own bodies, and not to those of a component in it.
  It reads a name that is a number as the number of a component. A material goes to
  bodies, and every place has it. A name can be used once, in capitals or not, and the
  materials of SolidCraft itself take theirs. Without a material, a body has Default.
---
"""

import solidcraft

EXPECTED = {
    "colored by the component": ["Own"],
    "the component that 1 means": [1],
    "the material of each body": {
        "Own": ["PETG", 1.27],
        "Inner": ["Default", 1.29],
        "Own (Part:2)": ["PETG", 1.27],
        "Inner (Part:2/1:1)": ["Default", 1.29],
    },
    "the name petg after PETG": "refused",
    "the name Steel": "refused",
    "its own materials": {
        "Steel": 7.85,
        "Stainless Steel": 8.0,
        "Cast Iron": 7.2,
        "Aluminum": 2.7,
        "Copper": 8.96,
        "Brass": 8.5,
        "Titanium": 4.43,
        "ABS Plastic": 1.06,
        "Nylon": 1.14,
        "PLA": 1.24,
        "Polycarbonate": 1.2,
        "Glass": 2.5,
    },
}


def observe():
    with solidcraft.headless() as session:
        part = _make(session)
        petg = {"name": "PETG", "density_g_cm3": 1.27}
        _run(session, "material.create", **petg)
        _run(session, "material.assign", bodies=["Own"], material="PETG")
        look = {"color": "#ff0000"}
        _run(session, "appearance.assign", components=["Part"], **look)
        colored = [body for body in ("Own", "Inner") if _has_color(session, body)]
        named = _run(session, "appearance.assign", components=["1"], **look)
        _run(session, "occurrence.copy", component=part, parent=0)
        bodies = session.measure()["bodies"]
        return {
            "colored by the component": colored,
            "the component that 1 means": named["components"],
            "the material of each body": {
                body["name"]: [body["material"], body["density_g_cm3"]]
                for body in bodies
            },
            "the name petg after PETG": _try_name(session, "petg"),
            "the name Steel": _try_name(session, "Steel"),
            "its own materials": _known(session),
        }


def _make(session):
    """Make a component Part, and in it one with the name 1; each has a body."""
    _run(session, "file.new")
    part = _run(session, "component.create", name="Part")["component"]
    _box(session, "Own")
    _run(session, "component.create", name="1", parent=part)
    _box(session, "Inner")
    _run(session, "component.activate", component=0)
    return part


def _has_color(session, body):
    chain = _run(session, "appearance.chain", target={"body": body})
    return any(step["look"] for step in chain["steps"])


def _try_name(session, name):
    try:
        _run(session, "material.create", name=name, density_g_cm3=2)
    except solidcraft.SolidCraftError:
        return "refused"
    return "accepted"


def _known(session):
    materials = _run(session, "material.list")["materials"]
    found = {one["name"]: one["density_g_cm3"] for one in materials}
    return {name: found.get(name) for name in EXPECTED["its own materials"]}


def _box(session, name):
    sizes = {"length": 10, "width": 10, "height": 10}
    _run(session, "solid.box", **sizes, operation="new", body_name=name)


def _run(session, command, **params):
    return session.call_command(id=command, params=params)
