"""Write MitCAD commands for a placed model.

A cut is a separate combine, because MitCAD refuses a shape that cuts directly and
happens to miss. Only what goes through everything has to cut directly, and what a
pattern repeats.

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
from cbf.backends.base import Change, Command, PlainCut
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
    Operation,
    Part,
    Patterned,
    Placed,
    Placement,
    Repeated,
    Scaled,
    Step,
    Tilted,
    can_change,
    grows,
    lofted_box,
    plain_cuts,
    turned_back,
)
from cbf.errors import NotSupportedError
from cbf.ir import Frame, Source
from cbf.ir.values import Vector


class Translator:
    """The commands for one model. Every feature gets the next number."""

    def __init__(self) -> None:
        self.commands: list[Command] = []
        self._features = 0
        self._last: list[str] | None = []
        """The ids of the features of the last step; None when no pattern takes them."""
        self._steps: dict[ir.Node, list[str] | None] = {}
        """Those of every step that is repeated later on."""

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
            case Step(inner, node):
                target = self._add_step(inner, is_used)
                self._steps[node] = self._last
                return target
            case Again():
                return self._add_again(part, is_used)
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

    def _add_step(self, part: Part, is_used: bool) -> str:
        """Add a step in such a way that MitCAD can repeat it, when it can."""
        if not isinstance(part, Combined) or not all(map(_is_direct, part.tools)):
            return self.add(part, is_used)
        target = self.add(part.base, is_used=True)
        how = (part.operation, part.source, is_used)
        self._last = self._work_apart([*part.tools], target, *how)
        return target

    def _add_again(self, part: Again, is_used: bool) -> str:
        """Let the program repeat steps that it made before.

        ---
        rules: [PATTERN-07]
        architecture: [ARCH-PATTERN-01]
        """
        target = self.add(part.base, is_used=True)
        uids: list[str] = []
        for step in part.steps:
            made = self._steps[step]
            if made is None:
                raise NotSupportedError(
                    f"{part.source}: MitCAD cannot repeat the step of "
                    f"{step.source}, because it cannot cut or join that shape at once. "
                    "Use a shape without a hole or a round edge of its own, and make "
                    "those as steps."
                )
            uids += made
        self._last = [self._repeat(part, uids, target, part.operation, is_used)]
        return target

    def _repeat(
        self,
        part: Patterned | Again,
        uids: list[str],
        target: str,
        operation: Operation,
        is_one: bool,
    ) -> str:
        """Repeat features on their body, and return the id of the pattern."""
        return self._feature(
            repeat(part.layout, "features", uids, part.source),
            layout=part.layout,
            changes=Change(operation, target),
            source=part.source,
            one_body=is_one,
        )

    def _add_shape(self, part: Placed) -> str:
        new = {"operation": "new_body", "participants": []}
        source = part.named.solid.source
        definition = {**self._define(part), **new}
        uid = self._feature(definition, shape=part.named, source=source)
        return f"{uid}.b0"

    def _define(self, part: Placed) -> dict[str, Any]:
        """Draw what a shape needs, and say how it is made of that."""
        if isinstance(part.solid, Drawing) and isinstance(part.solid.swept, ir.Through):
            part = turned_back(part)  # MitCAD only has planes that are no image.
        solid = part.solid
        if isinstance(solid, ir.TaperedBox):
            return self._draw_loft(lofted_box(solid, part.frame))
        if isinstance(solid, Drawing) and isinstance(solid.swept, ir.Loft):
            return self._draw_loft(part)
        if isinstance(solid, Drawing):
            uid = self._draw(solid, part.frame)
            return sweep(solid, part.frame, uid)
        return shape(solid, part.frame)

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
        self._last = [self._feature(definition, source=part.source, finish=part)]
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
        self._last = [self._feature(hole(part, target, sketch), **details)]
        return target

    def _add_openings(self, part: Opened, is_used: bool) -> str:
        """Cut through everything, one opening after the other.

        Every next one needs the body in one piece, because it knows only one id.
        """
        target = self.add(part.base, is_used=True)
        openings: list[Part] = []
        for one in part.openings:
            growing, rest = _apart(one)
            openings += growing + rest
        self._last = self._work_apart(openings, target, "cut", part.source, is_used)
        return target

    def _add_combine(self, part: Combined, is_used: bool) -> str:
        """Cut or join everything, and let the program repeat what is in a pattern.

        What is not in a pattern goes at once. MitCAD cannot repeat a combine, so what
        it repeats has to cut or join directly.

        ---
        architecture: [ARCH-CUT-01, ARCH-PATTERN-01]
        probes: [PROBE-PATTERN-08]
        """
        if cuts := plain_cuts(part):
            return self._add_cuts(cuts, is_used)
        target = self.add(part.base, is_used=True)
        rows, others = self._sorted_out(part)
        if others:
            made = [body for tool in others for body in self._add_bodies(tool)]
            is_one = is_used or bool(rows) or part.operation == "join"
            definition = _combine(part.operation, target, made)
            self._feature(definition, one_body=is_one, source=part.source)
        self._work_apart(rows, target, part.operation, part.source, is_used)
        self._last = None
        return target

    def _add_cuts(self, cuts: list[Combined], is_used: bool) -> str:
        """Cut with one shape after the other, each in a feature of its own.

        ---
        architecture: [ARCH-CUT-01]
        """
        target = self.add(cuts[0].base, is_used=True)
        for cut in cuts:
            (tool,), is_last = cut.tools, cut is cuts[-1]
            self._feature(
                {**self._define(tool), "operation": "cut", "participants": [target]},
                shape=tool.named,
                source=cut.source,
                changes=Change("cut", target),
                cuts=PlainCut(target, is_last),
                one_body=is_used and is_last,
            )
        self._last = None
        return target

    def _sorted_out(self, part: Combined) -> tuple[list[Part], list[Part]]:
        """Return the tools that work directly, and those that need a combine."""
        if part.operation == "intersect":
            return [], list(part.tools)
        rows, others = [], []
        for tool in part.tools:
            growing, rest = _apart(tool) if part.operation == "cut" else ([], [tool])
            rows += growing
            for one in rest:
                is_row = isinstance(one, Patterned) and _is_direct(one)
                if is_row and isinstance(one.layout, Flip):
                    is_row = not can_change(part)
                (rows if is_row else others).append(one)
        return rows, others

    def _work_apart(
        self,
        tools: list[Part],
        target: str,
        operation: Operation,
        source: Source | None,
        is_used: bool,
    ) -> list[str]:
        """Cut or join with every tool by itself, and return the ids of the features.

        Every next one needs the body in one piece, because it knows only one id.
        """
        uids: list[str] = []
        for number, tool in enumerate(tools, 1):
            is_one = is_used or number < len(tools)
            uids += self._work_on(target, tool, operation, source, is_one)
        return uids

    def _work_on(
        self,
        target: str,
        tool: Part,
        operation: Operation,
        source: Source | None,
        is_one: bool,
    ) -> list[str]:
        """Cut or join directly with one tool, and repeat that when it is a pattern."""
        if isinstance(tool, Combined):
            pieces = [tool.base, *tool.tools]
            return self._work_apart(pieces, target, operation, source, is_one)
        if isinstance(tool, Patterned):
            uids = self._work_on(target, tool.base, operation, source, is_one=True)
            return [*uids, self._repeat(tool, uids, target, operation, is_one)]
        result = {"operation": operation, "participants": [target]}
        uid = self._feature(
            {**self._define(tool), **result},
            shape=tool.named,
            source=source,
            changes=Change(operation, target),
            one_body=is_one,
        )
        return [uid]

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


def cut(number: int, target: str, tools: list[str], **details: Any) -> Command:
    """Cut with bodies that there are already."""
    definition = _combine("cut", target, tools)
    return Command("add_feature", {"uid": f"F{number}", "def": definition}, **details)


def complete(command: Command, **details: Any) -> Command:
    """Return a command with something in its definition filled in."""
    definition = {**command.params["def"], **details}
    return replace(command, params={**command.params, "def": definition})


def _is_direct(tool: Part) -> bool:
    """Tell whether MitCAD can cut or join this without making a body first."""
    match tool:
        case Placed():
            return True
        case Combined("join", base, tools):
            return all(_is_direct(one) for one in (base, *tools))
        case Patterned(base):
            return _is_direct(base)
    return False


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
