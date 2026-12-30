"""Make components in MitCAD, and place them.

The commands use names, so that they are easy to read. MitCAD can take a name for an id
of its own, such as C2. So just before a command runs, its names become
the ids of MitCAD.

---
architecture: [ARCH-COMPONENT-01, ARCH-BACKEND-01]
probes: [PROBE-COMPONENT-02]
complexity: medium
reason: It keeps track of the places that MitCAD numbers itself.
"""

from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from typing import Any

from cbf.backends.base import Command
from cbf.backends.parameters import split
from cbf.backends.plan import Definition, Part, Placement
from cbf.ir import Frame
from cbf.ir.values import Vector

MOVE = "move_occurrence"
"""The kind of feature that moves a component."""

_DESIGN = "Root"
"""How MitCAD calls the design itself."""
_EMPTY = "Component1:1"
"""MitCAD starts a new design with this empty component."""

COMMANDS = (
    "activate_component",
    "copy_occurrence",
    "create_component",
    "delete_occurrence",
)


class Components:
    """Writes the commands. A part is made once, and then placed again."""

    def __init__(
        self,
        commands: list[Command],
        add_solid: Callable[[Part], Any],
        next_id: Callable[[], str],
    ) -> None:
        self._commands = commands
        self._add_solid = add_solid
        self._next_id = next_id
        self._active = ""
        self._places: Counter[str] = Counter()
        self._looks: set[str] = set()
        """The ids of the materials and the appearances that are made."""

    def add(self, model: Placement) -> None:
        """Add the component that is the whole model, in a design with nothing else."""
        self._activate(_DESIGN, model.definition)
        self._add("delete_occurrence", {"occurrence": _EMPTY}, model.definition)
        self._place(model, _DESIGN)
        self._activate(_DESIGN, model.definition)

    def _place(self, part: Placement, parent: str) -> None:
        """Make a part, or place it again. MitCAD puts both in the active component."""
        made = part.definition
        fixed, moving = split(part.frame.origin)
        where = {"transform": rows_of(Frame(part.frame.rotation, fixed))}
        self._activate(parent, made)
        self._places[made.name] += 1
        occurrence = f"{made.name}:{self._places[made.name]}"
        if self._places[made.name] > 1:
            again = {"occurrence": f"{made.name}:1", **where}
            self._add("copy_occurrence", again, made)
        else:
            self._add("create_component", {"name": made.name, **where}, made)
            self._active = made.name
            self._fill(made)
        if moving:
            self._activate(parent, made)
            self._move(occurrence, moving, made)

    def _move(self, occurrence: str, by: Vector, made: Definition) -> None:
        """Move a place further. A transform takes only numbers, and this a formula.

        ---
        architecture: [ARCH-PARAMETER-01]
        probes: [PROBE-PARAMETER-02]
        """
        way = {"type": "translate_xyz", **dict(zip("xyz", by, strict=True))}
        move = {"type": MOVE, "occurrences": [occurrence], "transform": way}
        self._add("add_feature", {"uid": self._next_id(), "def": move}, made)

    def _fill(self, made: Definition) -> None:
        for part in made.parts:
            if isinstance(part, Placement):
                self._place(part, made.name)
            else:
                self._activate(made.name, made)
                self._add_solid(part)
        self._add_material(made)
        self._add_color(made)

    def _add_material(self, made: Definition) -> None:
        """Give a component its material, for all its own bodies.

        ---
        architecture: [ARCH-MATERIAL-01]
        probes: [PROBE-MATERIAL-02]
        """
        if material := made.material:
            if material.name not in self._looks:
                self._looks.add(material.name)
                new = {"name": material.name, "density": material.density}
                if material.color:
                    new["appearance"] = self._appearance(material.color, made)
                self._add("create_material", new, made)
            given = {"component": made.name, "material": material.name}
            if material.color:
                # Without this, MitCAD does not show the color of the material.
                given["appearance_id"] = self._appearance(material.color, made)
            self._add("set_component_material", given, made)

    def _add_color(self, made: Definition) -> None:
        """Give the bodies of a component their color.

        ---
        architecture: [ARCH-MATERIAL-01]
        probes: [PROBE-MATERIAL-02]
        """
        if color := made.color:
            given = {
                "component": made.name,
                "appearance": self._appearance(color, made),
            }
            self._add("set_body_appearance", given, made)

    def _appearance(self, color: str, made: Definition) -> str:
        """Return the id of a color, and make it the first time."""
        name = f"cbf_{color[1:]}"
        if color not in self._looks:
            self._looks.add(color)
            parts = [int(color[at : at + 2], 16) / 255 for at in (1, 3, 5)]
            new = {"id": name, "name": color, "base_color": parts}
            self._add("create_appearance", new, made)
        return name

    def _activate(self, name: str, made: Definition) -> None:
        """Let new solids and components go to a component."""
        if name != self._active:
            self._add("activate_component", {"component": name}, made)
            self._active = name

    def _add(self, name: str, params: dict[str, Any], made: Definition) -> None:
        self._commands.append(Command(name, params, source=made.source))


class Ids:
    """The ids that MitCAD gave to the components, and to their places."""

    def __init__(self) -> None:
        self._components = {_DESIGN: "C0"}
        self._occurrences: dict[str, str] = {}
        self._places: Counter[str] = Counter()

    def fill_in(self, command: Command) -> Command:
        """Return the command with ids instead of names."""
        params = dict(command.params)
        if "component" in params:
            params["component"] = self._components[params["component"]]
        if command.name == "copy_occurrence":
            params["occurrence"] = self._occurrences[params["occurrence"]]
        if command.name == "add_feature":
            move = dict(params["def"])
            move["occurrences"] = [
                self._occurrences[one] for one in move["occurrences"]
            ]
            params["def"] = move
        return replace(command, params=params)

    def of(self, component: str) -> str:
        """Return the id of a component."""
        return self._components[component]

    def remember(self, command: Command, result: dict[str, Any]) -> None:
        """Keep the ids of a new component or place."""
        if command.name == "create_component":
            name = command.params["name"]
            self._components[name] = result["component"]
        elif command.name == "copy_occurrence":
            name = command.params["occurrence"].rpartition(":")[0]
        else:
            return
        self._places[name] += 1
        self._occurrences[f"{name}:{self._places[name]}"] = result["occurrence"]


def rows_of(frame: Frame) -> list[list[float]]:
    """Write a place as the rows of a matrix."""
    return [
        [*row, offset] for row, offset in zip(frame.rotation, frame.origin, strict=True)
    ]
