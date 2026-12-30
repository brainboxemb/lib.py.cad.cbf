"""Write SolidCraft commands for a placed model.

---
architecture:
  - ARCH-PLAN-01
  - ARCH-CUT-01
  - ARCH-COMBINE-01
  - ARCH-EDGE-01
  - ARCH-PATTERN-01
  - ARCH-MIRROR-01
  - ARCH-HOLE-01
  - ARCH-SHELL-01
  - ARCH-TAPER-01
  - ARCH-SCALE-01
  - ARCH-SPLIT-01
  - ARCH-THROUGH-01
  - ARCH-COMPONENT-01
probes:
  - PROBE-CUT-01
  - PROBE-COMBINE-01
  - PROBE-SPLIT-01
  - PROBE-FILLET-01
  - PROBE-PATTERN-01
  - PROBE-MIRROR-01
complexity: high
reason: One class has a function for every kind of part.
"""

from dataclasses import replace
from typing import Any

from cbf.backends.base import Command
from cbf.backends.parameters import drift, split
from cbf.backends.plan import (
    Combined,
    Drawing,
    Drilled,
    Finished,
    Halved,
    Hollow,
    Mirrored,
    Opened,
    Part,
    Patterned,
    Placed,
    Placement,
    Scaled,
    Tilted,
)
from cbf.backends.solidcraft.components import Components
from cbf.backends.solidcraft.holes import hole
from cbf.backends.solidcraft.patterns import number_of, repeat
from cbf.backends.solidcraft.shapes import shape, turn
from cbf.backends.solidcraft.sketches import sweep
from cbf.ir import Source


class Translator:
    """The commands for one model. Every new body gets the next number."""

    def __init__(self) -> None:
        self.commands: list[Command] = []
        self._bodies = 0
        self._holes = 0
        self._openings = 0

    def add(self, part: Part, is_used: bool = False) -> str:
        """Add the commands for a part and return the name of its body.

        A part that is used in another operation must be one body, because the next
        command knows only one name.
        """
        match part:
            case Placed():
                return self._add_shape(part)
            case Finished():
                return self._add_finish(part)
            case Hollow():
                return self._add_shell(part, is_used)
            case Tilted():
                return self._add_draft(part, is_used)
            case Scaled():
                return self._add_scale(part)
            case Halved():
                return self._add_split(part, is_used)
            case Drilled():
                return self._add_holes(part, is_used)
            case Opened():
                return self._add_openings(part, is_used)
            case Patterned() | Mirrored():
                target, *copies = self._add_bodies(part)
                if copies:
                    self.commands.append(join(target, copies, part.source))
                return target
            case Combined():
                return self._add_combine(part, is_used)

    def _add_bodies(self, part: Part) -> list[str]:
        """Add a part that may be more than one body, and return all names.

        ---
        architecture: [ARCH-PATTERN-01]
        """
        if not isinstance(part, Patterned | Mirrored):
            return [self.add(part, is_used=True)]
        bodies = self._add_bodies(part.base)
        layout = part.layout
        # A place that is left out uses a name too.
        each = len(layout.places) + len(layout.skip) - 1
        names = [f"Body{self._bodies + 1 + n}" for n in range(len(bodies) * each)]
        self._bodies += len(names)
        copied = {"bodies": bodies, "body_names": names}
        self.commands.append(repeat(part, copied))
        numbers = sorted(number_of(layout, place) for place in layout.places[1:])
        copies = [
            names[body * each + number - 1]
            for body in range(len(bodies))
            for number in numbers
        ]
        if isinstance(part, Mirrored):
            remove = Command("solid.remove", {"bodies": bodies}, source=part.source)
            self.commands.append(remove)
            return copies
        return bodies + copies

    def _add_shape(self, part: Placed) -> str:
        self._bodies += 1
        body = f"Body{self._bodies}"
        self._extend(_make(part, {"operation": "new", "body_name": body}, body), part)
        return body

    def _add_finish(self, part: Finished) -> str:
        """Round edges or cut them off."""
        target = self.add(part.base, is_used=True)
        params = {
            "body": target,
            "edges": [choice.text for choice in part.edges],
            "radius" if part.operation == "fillet" else "distance": part.size,
            "tangent_chain": part.tangent_chain,
        }
        command = Command(f"solid.{part.operation}", params)
        self.commands.append(replace(command, source=part.source, finish=part))
        return target

    def _add_shell(self, part: Hollow, is_used: bool) -> str:
        """Leave only walls. With enough open faces they are loose from each other."""
        target = self.add(part.base, is_used=True)
        params = {
            "body": target,
            "faces": [face.side for face in part.open],
            "thickness": part.thickness,
            "direction": "inside",
            "tangent_chain": False,
        }
        details = {"source": part.source, "hollow": part, "one_body": is_used}
        self.commands.append(Command("solid.shell", params, **details))
        return target

    def _add_draft(self, part: Tilted, is_used: bool) -> str:
        """Tilt faces. To which side is only known when the solid is there."""
        target = self.add(part.base, is_used=True)
        normal = part.fixed.direction((0.0, 0.0, 1.0))
        params = {
            "body": target,
            "faces": [face.side for face in part.faces],
            "angle": part.angle,
            "neutral": {"origin": list(part.fixed.origin), "normal": list(normal)},
        }
        details = {"source": part.source, "tilted": part, "one_body": is_used}
        self.commands.append(Command("solid.draft", params, **details))
        return target

    def _add_scale(self, part: Scaled) -> str:
        """Scale along the axes, and turn it afterwards when that is needed."""
        target = self.add(part.base, is_used=True)
        first, *_ = factors = list(part.how.factors)
        size = {"factors": factors} if len(set(factors)) > 1 else {"factor": first}
        about, _ = split(part.how.about)
        params = {"bodies": [target], **size, "origin": list(about)}
        made = [Command("solid.scale", params)]
        if far := drift(part.how.about, part.how.factors):
            params = {"bodies": [target], "translate": list(far)}
            reason = "solid.scale takes no formula for its origin"
            made.append(Command("solid.move", params, reason=reason))
        if part.how.turn:
            reason = "solid.scale only follows the axes"
            made += turn(target, part.how.turn, reason)
        self.commands += [replace(one, source=part.source) for one in made]
        return target

    def _add_split(self, part: Halved, is_used: bool) -> str:
        """Split at a plane. Which bodies to remove is only known afterwards."""
        target = self.add(part.base, is_used=True)
        plane = {"origin": list(part.origin), "normal": list(part.normal)}
        params = {"body": target, "plane": plane}
        details = {"source": part.source, "halved": part, "one_body": is_used}
        self.commands.append(Command("solid.split_body", params, **details))
        return target

    def _add_holes(self, part: Drilled, is_used: bool) -> str:
        """Drill all holes in one command. A wide one can split the body."""
        target = self.add(part.base, is_used=True)
        self._holes += 1
        for command in hole(part, target, f"Hole points {self._holes}"):
            command = replace(command, source=part.source)
            if command.name == "solid.hole":
                command = replace(command, one_body=is_used, drilled=part)
            self.commands.append(command)
        return target

    def _add_openings(self, part: Opened, is_used: bool) -> str:
        """Cut through everything, one opening after the other.

        Every next one needs the body in one piece, because it knows only one name.
        """
        target = self.add(part.base, is_used=True)
        last = part.openings[-1]
        for opening in part.openings:
            is_one = is_used or opening is not last
            result = {"operation": "cut", "targets": [target]}
            details = {"source": part.source}
            if isinstance(opening, Placed):
                made = _make(opening, result, None)
                self._extend(made, opening, one_body=is_one, **details)
                continue
            self._openings += 1
            name = f"Opening {self._openings}"
            made = _make(opening.base, {**result, "name": name}, None)
            self._extend(made, opening.base, one_body=True, **details)
            copies = repeat(opening, {"features": [name], "participants": [target]})
            self.commands.append(replace(copies, cuts=target, one_body=is_one))
        return target

    def _add_combine(self, part: Combined, is_used: bool) -> str:
        target = self.add(part.base, is_used=True)
        if not is_used and self._cut_directly(part, target):
            return target
        tools = [body for tool in part.tools for body in self._add_bodies(tool)]
        if part.operation == "join":
            self.commands.append(join(target, tools, part.source))
        else:
            params = _combine(part.operation, target, tools)
            details = {"one_body": is_used, "source": part.source}
            self.commands.append(Command("solid.combine", params, **details))
        return target

    def _cut_directly(self, part: Combined, target: str) -> bool:
        """Cut with one shape in the command that makes it, when that is possible."""
        first, *others = part.tools
        if part.operation != "cut" or others or not isinstance(first, Placed):
            return False
        made = _make(first, {"operation": "cut", "targets": [target]}, None)
        self._extend(made, first, source=part.source)
        return bool(made)

    def _extend(self, made: list[Command], part: Placed, **details: Any) -> None:
        """Add commands; the one that makes the solid remembers which shape it is."""
        line = part.named.solid.source
        for command in made:
            command = replace(command, source=command.source or line)
            if "operation" in command.params:
                command = replace(command, shape=part.named, **details)
            self.commands.append(command)


def translate(model: Part | Placement) -> list[Command]:
    """Return the commands that build a placed model: one body, or a component."""
    translator = Translator()
    if isinstance(model, Placement):
        Components(translator.commands, translator.add).add(model)
    else:
        translator.add(model)
    return translator.commands


def join(target: str, tools: list[str], source: Source | None = None) -> Command:
    """Join bodies to one body, also when they do not touch."""
    combine = _combine("join", target, tools)
    return Command("solid.combine", {**combine, "touching": "one_body"}, source=source)


def _make(part: Placed, result: dict[str, Any], body: str | None) -> list[Command]:
    """Make a shape; without a body name it must fit in one command, or be empty."""
    make = sweep if isinstance(part.solid, Drawing) else shape
    return make(part.solid, part.frame, result, body)


def _combine(operation: str, target: str, tools: list[str]) -> dict[str, Any]:
    return {
        "operation": operation,
        "target": target,
        "tools": tools,
        "keep_tools": False,
    }
