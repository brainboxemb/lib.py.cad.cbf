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

from cbf import ir
from cbf.backends.base import Change, Command, PlainCut
from cbf.backends.parameters import drift, split
from cbf.backends.plan import (
    Again,
    Combined,
    Drawing,
    Drilled,
    Finished,
    Flip,
    Halved,
    Hollow,
    Mirrored,
    Opened,
    Opening,
    Operation,
    Part,
    Patterned,
    Placed,
    Placement,
    Scaled,
    Step,
    Tilted,
    can_change,
    plain_cuts,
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
        self._named: dict[str, int] = {}
        """How many features have each kind of name."""
        self._chosen = 0
        """How many later steps choose edges or faces of the body of this moment."""
        self._last: list[str] = []
        """The names of the features of the last step."""
        self._steps: dict[ir.Node, list[str]] = {}
        """Those of every step that is repeated later on."""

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
            case Step(inner, node):
                target = self._add_step(inner, is_used)
                self._steps[node] = self._last
                return target
            case Again():
                return self._add_again(part, is_used)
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

    def _add_step(self, part: Part, is_used: bool) -> str:
        """Add a step under a name, so that a pattern can repeat it."""
        match part:
            case Finished():
                name = self._name(part.operation.capitalize())
                target = self._add_finish(part, {"name": name})
                self._last = [name]
                return target
            case Opened():
                return self._add_openings(part, is_used, is_step=True)
            case Drilled():
                name = self._name("Hole")
                target = self._add_holes(part, is_used, {"name": name})
                self._last = [name]
                return target
            case Combined():
                target = self.add(part.base, is_used=True)
                self._work_on(target, part, is_used, is_step=True)
                return target
        return self.add(part, is_used)

    def _add_again(self, part: Again, is_used: bool) -> str:
        """Let the program repeat steps that it made before.

        ---
        architecture: [ARCH-PATTERN-01]
        """
        target = self.add(part.base, is_used=True)
        names = [name for step in part.steps for name in self._steps[step]]
        self._last = [self._repeat(part, names, target, part.operation, is_used)]
        return target

    def _repeat(
        self,
        part: Patterned | Again,
        names: list[str],
        target: str,
        operation: Operation,
        is_one: bool,
    ) -> str:
        """Repeat features on their body, and return the name of the pattern."""
        name = self._name("Mirror" if isinstance(part.layout, Flip) else "Pattern")
        copied = {"features": names, "participants": [target], "name": name}
        changes = Change(operation, target)
        command = replace(repeat(part, copied), changes=changes, one_body=is_one)
        self.commands.append(command)
        return name

    def _name(self, kind: str) -> str:
        """Return a name for a feature that no other one has."""
        self._named[kind] = self._named.get(kind, 0) + 1
        return f"{kind} {self._named[kind]}"

    def _add_chosen(self, base: Part) -> str:
        """Add a part of which the next step chooses edges or faces."""
        self._chosen += 1
        target = self.add(base, is_used=True)
        self._chosen -= 1
        return target

    def _add_finish(self, part: Finished, named: dict[str, str] | None = None) -> str:
        """Round edges or cut them off."""
        target = self._add_chosen(part.base)
        params = {
            "body": target,
            "edges": [choice.text for choice in part.edges],
            "radius" if part.operation == "fillet" else "distance": part.size,
            "tangent_chain": part.tangent_chain,
            **(named or {}),
        }
        command = Command(f"solid.{part.operation}", params)
        self.commands.append(replace(command, source=part.source, finish=part))
        return target

    def _add_shell(self, part: Hollow, is_used: bool) -> str:
        """Leave only walls. With enough open faces they are loose from each other."""
        target = self._add_chosen(part.base)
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
        target = self._add_chosen(part.base)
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

    def _add_holes(
        self, part: Drilled, is_used: bool, named: dict[str, str] | None = None
    ) -> str:
        """Drill all holes in one command. A wide one can split the body."""
        target = self.add(part.base, is_used=True)
        self._holes += 1
        for command in hole(part, target, f"Hole points {self._holes}"):
            command = replace(command, source=part.source)
            if command.name == "solid.hole":
                params = {**command.params, **(named or {})}
                details = {"one_body": is_used, "drilled": part}
                command = replace(command, params=params, **details)
            self.commands.append(command)
        return target

    def _add_openings(self, part: Opened, is_used: bool, is_step: bool = False) -> str:
        """Cut through everything, one opening after the other.

        Every next one needs the body in one piece, because it knows only one name.
        """
        target = self.add(part.base, is_used=True)
        last, self._last = part.openings[-1], []
        for opening in part.openings:
            is_one = is_used or opening is not last
            self._last += self._open(target, opening, part, is_one, is_step)
        return target

    def _open(
        self, target: str, opening: Opening, part: Opened, is_one: bool, is_step: bool
    ) -> list[str]:
        """Cut one opening, or repeat such a cut. Return the names that they got."""
        if isinstance(opening, Patterned):
            names = self._open(target, opening.base, part, is_one=True, is_step=True)
            return [*names, self._repeat(opening, names, target, "cut", is_one)]
        result = {"operation": "cut", "targets": [target]}
        names = [self._name("Opening")] if is_step else []
        if names:
            result["name"] = names[0]
        details = {"source": part.source, "one_body": is_one}
        self._extend(_make(opening, result, None), opening, **details)
        return names

    def _add_combine(self, part: Combined, is_used: bool) -> str:
        cuts = plain_cuts(part)
        if len(cuts) > 1 and not self._chosen:
            return self._add_cuts(cuts, is_used)
        target = self.add(part.base, is_used=True)
        self._work_on(target, part, is_used)
        return target

    def _add_cuts(self, cuts: list[Combined], is_used: bool) -> str:
        """Cut with one shape after the other, each in a command of its own.

        ---
        architecture: [ARCH-CUT-01]
        """
        target = self.add(cuts[0].base, is_used=True)
        for cut in cuts:
            (tool,), is_last = cut.tools, cut is cuts[-1]
            made = _make(tool, {"operation": "cut", "targets": [target]}, None)
            if not made:  # It takes more commands, so it is a body first.
                self._work_once(target, cut, True, None, is_last=False)
                continue
            details = {"one_body": is_used and is_last, "source": cut.source}
            self._extend(made, tool, cuts=PlainCut(target, is_last), **details)
        return target

    def _work_on(
        self, target: str, part: Combined, is_used: bool, is_step: bool = False
    ) -> None:
        """Cut or join everything, and let the program repeat what is in a pattern.

        What is not in a pattern goes at once.

        ---
        architecture: [ARCH-CUT-01, ARCH-PATTERN-01]
        probes: [PROBE-PATTERN-07]
        """
        rows = [tool for tool in part.tools if _is_row(part, tool)]
        others = tuple(tool for tool in part.tools if tool not in rows)
        names: list[str] = []
        if others:
            name = self._name(part.operation.capitalize()) if is_step else None
            rest = replace(part, tools=others)
            self._work_once(target, rest, is_used, name, is_last=not rows)
            names += [name] if name else []
        for row in rows:
            is_one = is_used or row is not rows[-1]
            names += self._work_in_row(target, part, row, is_used, is_one)
        self._last = names

    def _work_in_row(
        self, target: str, part: Combined, row: Patterned, is_used: bool, is_one: bool
    ) -> list[str]:
        """Cut or join the first one, and repeat that. Return the names of both."""
        if _is_row(part, row.base):
            names = self._work_in_row(target, part, row.base, is_used, is_one=True)
        else:
            names = [self._name(part.operation.capitalize())]
            first = replace(part, tools=(row.base,))
            self._work_once(target, first, is_used, names[0], is_last=False)
        again = self._repeat(row, names, target, part.operation, is_one)
        return [*names, again]

    def _work_once(
        self,
        target: str,
        part: Combined,
        is_used: bool,
        name: str | None,
        is_last: bool,
    ) -> None:
        """Combine with all tools at once, or cut directly when that is possible.

        A direct cut does not tell which faces became one. So we only do it when no
        edge or face is chosen later.

        The body must stay in one piece when something else follows.
        """
        is_one, named = is_used or not is_last, {"name": name} if name else {}
        if not self._chosen and self._work_directly(part, target, named, is_one):
            return
        tools = [body for tool in part.tools for body in self._add_bodies(tool)]
        params = {**_combine(part.operation, target, tools), **named}
        if part.operation == "join":
            params["touching"] = "one_body"
        details = {"one_body": is_one, "source": part.source}
        self.commands.append(Command("solid.combine", params, **details))

    def _work_directly(
        self, part: Combined, target: str, named: dict[str, str], is_one: bool
    ) -> bool:
        """Cut with one shape in the command that makes it, when that is possible.

        A join does that only for a pattern, which repeats it.
        """
        first, *others = part.tools
        can_join = part.operation == "join" and named
        if others or not isinstance(first, Placed):
            return False
        if part.operation != "cut" and not can_join:
            return False
        result = {"operation": part.operation, "targets": [target]}
        made = _make(first, {**result, **named}, None)
        details = {"one_body": is_one, "source": part.source}
        self._extend(made, first, **details)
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


def _is_row(part: Combined, tool: Part) -> bool:
    """Tell whether the program can repeat what this tool does."""
    if part.operation == "intersect" or not isinstance(tool, Patterned):
        return False
    return not isinstance(tool.layout, Flip) or not can_change(part)


def join(target: str, tools: list[str], source: Source | None = None) -> Command:
    """Join bodies to one body, also when they do not touch."""
    combine = _combine("join", target, tools)
    return Command("solid.combine", {**combine, "touching": "one_body"}, source=source)


def cut(target: str, tools: list[str]) -> Command:
    """Cut with bodies that there are already."""
    return Command("solid.combine", _combine("cut", target, tools))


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
