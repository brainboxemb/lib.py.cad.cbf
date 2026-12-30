"""Give the bodies of a component a material in SolidCraft.

---
architecture: [ARCH-MATERIAL-01]
probes: [PROBE-MATERIAL-01]
"""

from collections.abc import Callable
from dataclasses import replace
from typing import Any

from cbf.backends.base import Command
from cbf.backends.materials import known_or_free
from cbf.backends.solidcraft.components import Numbers
from cbf.ir import Material

_NO_MATERIAL = "Default"
"""How SolidCraft calls it when a body has no material."""


class Materials:
    """Makes the materials, and finds the bodies that get them."""

    def __init__(self, run: Callable[[Command], dict[str, Any]], numbers: Numbers):
        self._run = run
        self._numbers = numbers
        self._names: dict[str, str] = {}
        """The name in SolidCraft of each material in the model."""

    def run(self, command: Command) -> None:
        """Run a command that makes a material or gives it to a component."""
        if command.name == "material.create":
            self._create(command)
        else:
            self._assign(command)

    def _create(self, command: Command) -> None:
        params = command.params
        wanted = Material(params["name"], params["density_g_cm3"], params.get("color"))
        known = self._run(Command("material.list", {}))["materials"]
        same, name = known_or_free(wanted, known, "density_g_cm3")
        self._names[wanted.name] = name
        if not same:
            self._run(replace(command, params={**params, "name": name}))

    def _assign(self, command: Command) -> None:
        """SolidCraft gives a material to bodies only, so look up those of the part."""
        component = self._numbers.of(command.params["component"])
        ask = Command("component.properties", {"component": component})
        bodies = [
            body["name"]
            for body in self._run(ask)["bodies"]
            if body["component"] == component
        ]
        name = self._names[command.params["material"]]
        self._run(replace(command, params={"bodies": bodies, "material": name}))


def density_of(body: dict[str, Any]) -> float | None:
    """Return the density in a measurement, or nothing without a material."""
    return None if body["material"] == _NO_MATERIAL else body["density_g_cm3"]
