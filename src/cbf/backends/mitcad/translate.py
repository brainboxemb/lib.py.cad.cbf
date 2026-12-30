"""Write MitCAD commands for a placed model.

A cut is a separate combine, because MitCAD refuses a shape that cuts directly and
happens to miss. Only what goes through everything has to cut directly.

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
  - PROBE-CUT-02
  - PROBE-COMBINE-02
  - PROBE-SPLIT-02
  - PROBE-FILLET-02
  - PROBE-PATTERN-02
  - PROBE-MIRROR-02
complexity: high
reason: One class has a function for every kind of part.
"""

from dataclasses import replace
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.mitcad.components import Components, rows_of
from cbf.backends.mitcad.following import (
    lay,
    radians,
    settle,
)
from cbf.backends.mitcad.holes import hole, points
from cbf.backends.mitcad.patterns import number_of, repeat
from cbf.backends.mitcad.shapes import shape
from cbf.backends.mitcad.sketches import loft, sketch, sweep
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
    Opening,
    Part,
    Patterned,
    Placed,
    Placement,
    Repeated,
    Scaled,
    Tilted,
    grows,
    lofted_box,
)
from cbf.ir import Frame, Source
from cbf.ir.values import Vector


class Translator:
    """The commands for one model. Every feature gets the next number."""

    def __init__(self) -> None:
        self.commands: list[Command] = []
        self._features = 0

    def add(self, part: Part, is_used: bool = False) -> str:
        """Add the commands for a part and return the id of its body.

        A part that is used in another operation must be one body, because the next
        command knows only one id.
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
                    joined = _combine("join", target, copies)
                    self._feature(joined, one_body=True, source=part.source)
                return target
            case Combined():
                return self._add_combine(part, is_used)

    def _add_bodies(self, part: Part) -> list[str]:
        """Add a part that may be more than one body, and return all ids.

        ---
        architecture: [ARCH-PATTERN-01]
        """
        if not isinstance(part, Patterned | Mirrored):
            return [self.add(part, is_used=True)]
        bodies = self._add_bodies(part.base)
        definition = repeat(part.layout, "bodies", bodies, part.source)
        uid = self._feature(definition, source=part.source, layout=part.layout)
        # A place that is left out keeps its numbers.
        copies = sorted(
            (number_of(part.layout, place) - 1) * len(bodies) + number
            for place in part.layout.places[1:]
            for number in range(len(bodies))
        )
        made = [f"{uid}.b{number}" for number in copies]
        if isinstance(part, Mirrored):
            remove = {"type": "remove_body", "bodies": bodies}
            self._feature(remove, source=part.source)
            return made
        return bodies + made

    def _add_shape(self, part: Placed) -> str:
        solid = part.solid
        if isinstance(solid, ir.TaperedBox):
            definition = self._draw_loft(lofted_box(solid, part.frame))
        elif isinstance(solid, Drawing) and isinstance(solid.swept, ir.Loft):
            definition = self._draw_loft(part)
        elif isinstance(solid, Drawing):
            uid = self._draw(part.solid, part.frame)
            definition = sweep(part.solid, part.frame, uid)
        else:
            definition = shape(part.solid, part.frame)
        new = {"operation": "new_body", "participants": []}
        source = part.named.solid.source
        uid = self._feature({**definition, **new}, shape=part.named, source=source)
        return f"{uid}.b0"

    def _draw_loft(self, part: Placed) -> dict[str, Any]:
        """Draw both sketches, and return how to go from the one to the other.

        ---
        architecture: [ARCH-TAPER-01]
        """
        start = part.solid
        end = replace(start, shapes=start.end)
        first = self._draw(start, part.frame)
        second = self._draw(end, part.frame.inside(start.swept.lies))
        return loft(first, second)

    def _draw(self, drawing: Drawing, frame: Frame) -> str:
        """Draw a sketch and return its id."""
        source = drawing.swept.source
        made, plane, moves = lay(frame, self.next_id, source)
        self.commands += made
        uid = self.next_id()
        self.commands += sketch(drawing, plane, uid, moves)
        return uid

    def _add_finish(self, part: Finished) -> str:
        """Round edges or cut them off."""
        target = self.add(part.base, is_used=True)
        if part.operation == "fillet":
            size = {"radius": part.size}
        else:
            size = {"size": {"type": "equal_distance", "distance": part.size}}
        edges = [choice.text for choice in part.edges]
        definition = {"type": part.operation, "body": target, "edges": edges, **size}
        self._feature(definition, source=part.source, finish=part)
        return target

    def _add_shell(self, part: Hollow, is_used: bool) -> str:
        """Leave only walls. With enough open faces they are loose from each other."""
        target = self.add(part.base, is_used=True)
        definition = {
            "type": "shell",
            "body": target,
            "faces": [face.side for face in part.open],
            "inside": part.thickness,
            "outside": 0,
            "tangent_chain": False,
        }
        details = {"source": part.source, "hollow": part, "one_body": is_used}
        self._feature(definition, **details)
        return target

    def _add_draft(self, part: Tilted, is_used: bool) -> str:
        """Tilt faces. To which side is only known when the solid is there."""
        target = self.add(part.base, is_used=True)
        normal = part.fixed.direction((0.0, 0.0, 1.0))
        definition = {
            "type": "draft",
            "body": target,
            "faces": [face.side for face in part.faces],
            "plane": {"origin": list(part.fixed.origin), "normal": list(normal)},
            "angle": radians(part.angle),
            "tangent_chain": False,
        }
        details = {"source": part.source, "tilted": part, "one_body": is_used}
        self._feature(definition, **details)
        return target

    def _add_scale(self, part: Scaled) -> str:
        """Scale along the axes, and turn it afterwards when that is needed."""
        target = self.add(part.base, is_used=True)
        x, y, z = part.how.factors
        if x == y == z:
            size = {"type": "uniform", "factor": x}
        else:
            size = {"type": "non_uniform", "x": x, "y": y, "z": z}
        about, _ = split(part.how.about)
        point = {"point": list(about)}
        scale = {"type": "scale", "bodies": [target], "point": point, "scale": size}
        self._feature(scale, source=part.source)
        if far := drift(part.how.about, part.how.factors):
            self._move(target, far, "scale takes no formula for its point", part.source)
        if turn := part.how.turn:
            fixed, moving = split(turn.origin)
            where = {"type": "free", "matrix": rows_of(Frame(turn.rotation, fixed))}
            move = {"type": "move", "bodies": [target], "transform": where}
            reason = "scale only follows the axes"
            self._feature(move, source=part.source, reason=reason)
            if moving:
                self._move(target, moving, reason, part.source)
        return target

    def _move(self, body: str, by: Vector, reason: str, source: Source | None) -> None:
        """Move a body by a distance that follows a parameter."""
        way = {"type": "translate_xyz", **dict(zip("xyz", by, strict=True))}
        move = {"type": "move", "bodies": [body], "transform": way}
        self._feature(move, source=source, reason=reason)

    def _add_split(self, part: Halved, is_used: bool) -> str:
        """Split at a plane, and keep what is on one side of it."""
        target = self.add(part.base, is_used=True)
        definition = {
            "type": "split_body",
            "bodies": [target],
            "tool": {"origin": list(part.origin), "normal": list(part.normal)},
            "keep": [{"side": "front" if part.is_positive else "back"}],
        }
        details = {"source": part.source, "halved": part, "one_body": is_used}
        self._feature(definition, **details)
        return target

    def _add_holes(self, part: Drilled, is_used: bool) -> str:
        """Drill all holes in one feature. A wide one can split the body."""
        target = self.add(part.base, is_used=True)
        made, plane, moves = lay(part.frame, self.next_id, part.source)
        self.commands += made
        sketch = self._feature(points(part, plane, moves), source=part.source)
        details = {"one_body": is_used, "source": part.source, "drilled": part}
        self._feature(hole(part, target, sketch), **details)
        return target

    def _add_openings(self, part: Opened, is_used: bool) -> str:
        """Cut through everything, one opening after the other.

        Every next one needs the body in one piece, because it knows only one id.
        """
        target = self.add(part.base, is_used=True)
        openings: list[Opening] = []
        for one in part.openings:
            growing, rest = _apart(one)
            openings += growing + rest
        last = openings[-1]
        for one in openings:
            self._cut(one, target, part.source, is_used or one is not last)
        return target

    def _add_combine(self, part: Combined, is_used: bool) -> str:
        target = self.add(part.base, is_used=True)
        growing, rest = [], list(part.tools)
        if part.operation == "cut":
            split_up = [_apart(tool) for tool in part.tools]
            growing = [one for found, _ in split_up for one in found]
            rest = [one for _, others in split_up for one in others]
        for one in growing:
            is_one = is_used or bool(rest) or one is not growing[-1]
            self._cut(one, target, part.source, is_one)
        made = [body for tool in rest for body in self._add_bodies(tool)]
        if made:
            is_one = is_used or part.operation == "join"
            definition = _combine(part.operation, target, made)
            self._feature(definition, one_body=is_one, source=part.source)
        return target

    def _cut(
        self, opening: Opening, target: str, source: Source | None, is_one: bool
    ) -> None:
        """Cut with one drawing at once, and let MitCAD repeat that cut."""
        first = opening if isinstance(opening, Placed) else opening.base
        uid = self._draw(first.solid, first.frame)
        cut = {"operation": "cut", "participants": [target]}
        made = self._feature(
            {**sweep(first.solid, first.frame, uid), **cut},
            shape=first.named,
            source=source,
            one_body=is_one or first is not opening,
        )
        if first is not opening:
            self._feature(
                repeat(opening.layout, "features", [made], opening.source),
                layout=opening.layout,
                cuts=target,
                source=opening.source,
                one_body=is_one,
            )

    def _feature(self, definition: dict[str, Any], **details: Any) -> str:
        """Add a feature under an id that we choose, so later commands can use it."""
        made, definition = settle(definition, self.next_id, details.get("source"))
        self.commands += made
        uid = self.next_id()
        params = {"uid": uid, "def": definition}
        self.commands.append(Command("add_feature", params, **details))
        return uid

    def next_id(self) -> str:
        """Return the id for the next feature."""
        self._features += 1
        return f"F{self._features}"


def translate(model: Part | Placement) -> list[Command]:
    """Return the commands that build a placed model: one body, or a component."""
    translator = Translator()
    if isinstance(model, Placement):
        Components(translator.commands, translator.add, translator.next_id).add(model)
    else:
        translator.add(model)
    return translator.commands


def join(number: int, target: str, tools: list[str]) -> Command:
    """Join bodies to one body, also when they do not touch."""
    combine = {**_combine("join", target, tools), "one_body": True}
    return Command("add_feature", {"uid": f"F{number}", "def": combine})


def complete(command: Command, **details: Any) -> Command:
    """Return a command with something in its definition filled in."""
    definition = {**command.params["def"], **details}
    return replace(command, params={**command.params, "def": definition})


def _apart(tool: Part) -> tuple[list[Patterned], list[Part]]:
    """Take the patterns out of a drawing whose number of copies follows a parameter.

    Return those patterns, and what is left of the tool.

    MitCAD takes only a plain number of copies in a sketch, and a formula when it
    repeats a cut.

    ---
    rules: [PARAMETER-05]
    architecture: [ARCH-PARAMETER-01]
    """
    if not isinstance(tool, Placed) or not isinstance(tool.solid, Drawing):
        return [], [tool]
    found, rest = [], []
    for one in tool.solid.shapes:
        if isinstance(one, Repeated) and grows(one.layout):
            first = replace(tool, solid=replace(tool.solid, shapes=one.shapes))
            found.append(Patterned(first, one.layout.inside(tool.frame), one.source))
        else:
            rest.append(one)
    if not rest:
        return found, []
    return found, [replace(tool, solid=replace(tool.solid, shapes=tuple(rest)))]


def _combine(operation: str, target: str, tools: list[str]) -> dict[str, Any]:
    return {
        "type": "combine",
        "target": target,
        "tools": tools,
        "operation": operation,
        "keep_tools": False,
        "new_component": False,
    }
