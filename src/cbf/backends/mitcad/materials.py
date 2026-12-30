"""Give a component its material and its color in MitCAD.

---
architecture: [ARCH-MATERIAL-01]
probes: [PROBE-MATERIAL-02]
"""

from dataclasses import replace

from cbf.backends.base import Command
from cbf.backends.materials import known_or_free
from cbf.backends.mitcad.components import Ids
from cbf.backends.mitcad.design import Design
from cbf.ir import Material

COMMANDS = (
    "create_appearance",
    "create_material",
    "set_body_appearance",
    "set_component_material",
)

_OTHER_NAMES = {"PLA": "PLA Plastic"}
"""What MitCAD calls a material that has another name in SolidCraft."""


class Materials:
    """Makes materials and colors, and finds the bodies that get a color."""

    def __init__(self, design: Design, ids: Ids) -> None:
        self._design = design
        self._ids = ids
        self._materials: dict[str, str] = {}
        """The id in MitCAD of each material in the model."""

    def run(self, command: Command) -> None:
        """Run a command that makes a material or a color, or gives it to a part."""
        match command.name:
            case "create_material":
                self._create(command)
            case "set_component_material":
                component = self._ids.of(command.params["component"])
                material = self._materials[command.params["material"]]
                given = {"component": component, "material": material}
                self._design.run(replace(command, params={**command.params, **given}))
            case "set_body_appearance":
                self._color(command)
            case _:
                self._design.run(command)

    def _create(self, command: Command) -> None:
        params = command.params
        look = params.get("appearance")
        color = look and look.replace("cbf_", "#")
        wanted = Material(params["name"], params["density"], color)
        known = self._design.query("materials")
        own = replace(wanted, name=_OTHER_NAMES.get(wanted.name, wanted.name))
        same, _ = known_or_free(own, known, "density")
        if not same:
            same, name = known_or_free(wanted, known, "density")
        if not same:
            same = self._design.run(replace(command, params={**params, "name": name}))
        self._materials[wanted.name] = same["id"]

    def _color(self, command: Command) -> None:
        """MitCAD gives a color to one body at a time."""
        component = self._ids.of(command.params["component"])
        for body in self._design.query("bodies"):
            if body["component"] == component:
                look = {"uid": body["uid"], "appearance": command.params["appearance"]}
                self._design.run(replace(command, params=look))
