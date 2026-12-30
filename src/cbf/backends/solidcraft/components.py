"""Make components in SolidCraft, and place them.

The commands use names, so that they are easy to read. SolidCraft can take a name for a
number, so just before a command runs, its names become the numbers of SolidCraft.

---
architecture: [ARCH-COMPONENT-01, ARCH-BACKEND-01]
probes: [PROBE-COMPONENT-01]
"""

from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from typing import Any

from cbf.backends.base import Command
from cbf.backends.plan import Definition, Part, Placement
from cbf.ir import Frame

_DESIGN = "root"
"""How SolidCraft calls the design itself."""


class Components:
    """Writes the commands. A part is made once, and then placed again."""

    def __init__(self, commands: list[Command], add_solid: Callable[[Part], Any]):
        self._commands = commands
        self._add_solid = add_solid
        self._active = _DESIGN
        self._places: Counter[str] = Counter()

    def add(self, model: Placement) -> None:
        """Add the component that is the whole model."""
        self._place(model, _DESIGN)
        self._activate(_DESIGN, model.definition)

    def _place(self, part: Placement, parent: str) -> None:
        """Make a part and move it, or place it again.

        SolidCraft draws at places in the world. So a part is made before it is moved,
        and before the component around it is.
        """
        made = part.definition
        is_new = made.name not in self._places
        self._places[made.name] += 1
        occurrence = f"{made.name}:{self._places[made.name]}"
        if is_new:
            self._make(made, parent)
        else:
            again = {"component": made.name, "parent": parent}
            self._add("occurrence.copy", again, made)
        if not is_new or part.frame != Frame():
            where = {"occurrence": occurrence, "to_matrix": _matrix(part.frame)}
            self._add("occurrence.move", where, made)

    def _make(self, made: Definition, parent: str) -> None:
        params = {"name": made.name, "parent": parent, "grounded": False}
        self._add("component.create", params, made)
        self._active = made.name
        for part in made.parts:
            if isinstance(part, Placement):
                self._place(part, made.name)
            else:
                self._activate(made.name, made)
                self._add_solid(part)

    def _activate(self, name: str, made: Definition) -> None:
        """Let new solids go to a component."""
        if name != self._active:
            self._add("component.activate", {"component": name}, made)
            self._active = name

    def _add(self, name: str, params: dict[str, Any], made: Definition) -> None:
        self._commands.append(Command(name, params, source=made.source))


class Numbers:
    """The numbers that SolidCraft gave to the components and their places."""

    def __init__(self) -> None:
        self._components: dict[str, int] = {_DESIGN: 0}
        self._occurrences: dict[str, int] = {}
        self._places: Counter[str] = Counter()

    def fill_in(self, command: Command) -> Command:
        """Return the command with numbers instead of names."""
        if not command.name.startswith(("component.", "occurrence.")):
            return command
        params = dict(command.params)
        for key in ("component", "parent"):
            if key in params:
                params[key] = self._components[params[key]]
        if "occurrence" in params:
            params["occurrence"] = self._occurrences[params["occurrence"]]
        return replace(command, params=params)

    def remember(self, command: Command, result: dict[str, Any]) -> None:
        """Keep the numbers of what a command made."""
        if command.name == "component.create":
            name = command.params["name"]
            self._components[name] = result["component"]
        elif command.name == "occurrence.copy":
            name = command.params["component"]
        else:
            return
        self._places[name] += 1
        self._occurrences[f"{name}:{self._places[name]}"] = result["occurrence"]


def _matrix(frame: Frame) -> list[float]:
    """Write a place as the rows of a matrix."""
    return [
        number
        for row, offset in zip(frame.rotation, frame.origin, strict=True)
        for number in (*row, offset)
    ]
