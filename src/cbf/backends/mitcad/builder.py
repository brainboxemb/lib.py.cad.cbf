"""Build a model in a design, and find out what only MitCAD knows.

Some commands need an answer first: which edges or areas there are. Others need a look
afterwards: whether a solid fell apart. So every command runs on its own.

---
architecture: [ARCH-BACKEND-01, ARCH-EDGE-01]
complexity: high
reason: It answers what a command needs before it runs, and checks what it made.
"""

from dataclasses import replace

from cbf import ir
from cbf.backends.base import (
    CUTS_NOTHING,
    FIRST_MISSES,
    NOTHING_LEFT,
    SPLITS_NOTHING,
    Command,
)
from cbf.backends.curves import Curves
from cbf.backends.edges import Holes, Known, Made
from cbf.backends.holes import refuse_beside
from cbf.backends.mitcad.components import COMMANDS, MOVE, Ids
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.edges import (
    choose_edges,
    choose_open_faces,
    choose_tilted_faces,
    face_names,
)
from cbf.backends.mitcad.holes import point_names
from cbf.backends.mitcad.materials import COMMANDS as LOOKS
from cbf.backends.mitcad.materials import Materials
from cbf.backends.mitcad.translate import complete, cut, join
from cbf.backends.mitcad.walls import refuse_broken_wall
from cbf.errors import BackendError

_MARGIN = 1e-4
"""In mm. MitCAD is off by up to 1e-7 in the outer sizes of a right solid."""

_MISSES = (
    "does not cut into any",
    "no bodies in the extrude direction",
    "reaches a body",
)
"""What MitCAD says when a cut hits nothing."""

_JOIN_NUMBERS = 100_000
"""Features that join pieces are numbered from here, apart from the translated ones."""


class Builder:
    """Runs commands in one design, and remembers what they made."""

    def __init__(self, design: Design) -> None:
        self._design = design
        self._pieces: dict[str, int | None] = {}
        self._made: dict[str, Known] = {}
        """What each feature made: the link with the names of MitCAD."""
        self._sketch = ""
        """The id of the last sketch."""
        self._curves = Curves()
        """What is drawn on it by separate commands."""
        self._last = ""
        """The id of the last curve, for a constraint that comes after it."""
        self._first = Curves()
        """What is drawn on the sketch before it, which a loft starts with."""
        self._waiting: list[str] = []
        """Bodies that the last of a row of cuts has to cut away."""
        self._has_parameters = False
        self._ids = Ids()
        self._materials = Materials(design, self._ids)

    def run(self, command: Command) -> None:
        """Run one command, with what it needs before and after it."""
        if command.name == "add_feature":
            self._add_feature(command)
        elif command.name in COMMANDS:
            self._add_component(command)
        elif command.name in LOOKS:
            self._materials.run(command)
        elif command.name == "add_parameter":
            self._has_parameters = True
            self._design.run(command)
        elif command.name == "set_configurations":
            self._design.run(command)
        else:
            self._draw(command)

    def _add_component(self, command: Command) -> None:
        """Make, place or choose a component, or remove the one that is not needed."""
        if command.name == "delete_occurrence":
            places = self._design.query("components")["occurrences"]
            if command.params["occurrence"] not in [one["name"] for one in places]:
                return
        result = self._design.run(self._ids.fill_in(command))
        self._ids.remember(command, result)

    def _add_feature(self, command: Command) -> None:
        self._remember(command)
        if command.cuts:
            self._cut(command)
            return
        if command.changes:
            self._change(command)
            return
        match command.params["def"]["type"]:
            case "sketch":
                self._sketch = command.params["uid"]
                self._first, self._curves = self._curves, Curves()
                self._design.run(command)
            case "extrude" | "revolve":
                self._design.run(self._find_areas(command))
                self._join_areas(command)
            case "loft":
                self._design.run(self._find_sections(command))
            case "fillet" if command.finish:
                self._add_fillet(command)
            case "chamfer" if command.finish:
                self._design.run(choose_edges(self._design, command, self._made))
                refuse_broken_wall(self._design, command)
            case "shell" | "draft" as kind if command.hollow or command.tilted:
                choose = choose_open_faces if kind == "shell" else choose_tilted_faces
                self._design.run(choose(self._design, command, self._made))
                self._check_pieces(command, command.params["def"]["body"], kind)
            case "combine" if self._has_parameters and _is_join(command):
                self._join_at_once(command)
            case "split_body":
                self._split(command)
            case "combine" if command.one_body or command.source:
                self._design.run(command)
                definition = command.params["def"]
                target, operation = definition["target"], definition["operation"]
                self._check_pieces(command, target, operation)
            case kind if kind == MOVE:
                self._design.run(self._ids.fill_in(command))
            case "hole":
                (body,) = command.params["def"]["participants"]
                self._check_places(command, body)
                self._design.run(command)
                self._check_pieces(command, body, "cut")
            case _:
                self._design.run(command)

    def _join_at_once(self, command: Command) -> None:
        """Make one body in the join itself, whatever the pieces are.

        A second join would name the pieces that there are now, and with another value
        of a parameter there can be others. How many there are is not known then.

        ---
        architecture: [ARCH-PARAMETER-01, ARCH-PIECES-01]
        """
        self._design.run(complete(command, one_body=True))
        self._pieces[command.params["def"]["target"]] = None

    def _change(self, command: Command) -> None:
        """Cut or join at once with a new shape, or repeat such steps.

        MitCAD refuses it when that hits nothing, so we say what is wrong.

        ---
        rules: [THROUGH-04, PATTERN-08]
        probes: [PROBE-THROUGH-02, PROBE-PATTERN-06, PROBE-PATTERN-08]
        """
        filled_in = command
        match command.params["def"]["type"]:
            case "extrude" | "revolve":
                filled_in = self._find_areas(command)
            case "loft":
                filled_in = self._find_sections(command)
        try:
            self._design.run(filled_in)
        except BackendError as error:
            if any(text in str(error) for text in _MISSES):
                solid = command.shape and command.shape.solid
                is_opening = solid is None or isinstance(solid, ir.Through)
                message = CUTS_NOTHING if is_opening else FIRST_MISSES
                raise BackendError(f"{command.place}{message}") from error
            raise
        self._check_pieces(command, command.changes.body, command.changes.operation)

    def _cut(self, command: Command) -> None:
        """Cut directly, or make a body first when that does not work.

        MitCAD refuses a direct cut that misses. And when a cut splits the solid, a next
        one would miss a piece. So then all cuts from there on are one combine.

        ---
        architecture: [ARCH-CUT-01]
        probes: [PROBE-CUT-01, PROBE-CUT-02]
        """
        uid, cuts = command.params["uid"], command.cuts
        kind = command.params["def"]["type"]
        if kind in ("extrude", "revolve"):
            command = self._find_areas(command)
        elif kind == "loft":
            command = self._find_sections(command)
        if not self._waiting:
            try:
                self._design.run(command)
            except BackendError as error:
                if not any(text in str(error) for text in _MISSES):
                    raise
            else:
                if cuts.is_last or not self._is_split(cuts.body, uid):
                    self._check_pieces(command, cuts.body, "cut")
                    return
            self._design.run(Command("delete_feature", {"uid": uid}))
        new = complete(command, operation="new_body", participants=[])
        self._design.run(new)
        self._join_areas(new)
        self._waiting.append(f"{uid}.b0")
        if cuts.is_last:
            number = _JOIN_NUMBERS + _number(command)
            details = {"one_body": command.one_body, "source": command.source}
            combine = cut(number, cuts.body, self._waiting, **details)
            self._waiting = []
            self._design.run(combine)
            self._check_pieces(combine, cuts.body, "cut")

    def _is_split(self, body: str, uid: str) -> bool:
        """Tell whether a cut made more bodies of one, or left nothing of it."""
        bodies = self._design.bodies()
        return body not in bodies or any(one.startswith(f"{uid}.") for one in bodies)

    def _split(self, command: Command) -> None:
        """Keep one side, and say it clearly when the plane misses the solid.

        ---
        rules: [SPLIT-03]
        probes: [PROBE-SPLIT-04]
        """
        (body,) = command.params["def"]["bodies"]
        try:
            self._design.run(command)
        except BackendError as error:
            if "does not divide" in str(error):
                raise BackendError(f"{command.place}{SPLITS_NOTHING}") from error
            raise
        self._check_pieces(command, body, "split")

    def _add_fillet(self, command: Command) -> None:
        """Round edges, and refuse a solid that became longer, wider or higher.

        MitCAD can make a wrong solid of a radius that is too large, without an error.
        A right fillet never makes the outside larger: in an inside corner it adds
        material, but only between the two faces.

        ---
        rules: [FILLET-03]
        probes: [PROBE-FILLET-02, PROBE-FILLET-03]
        """
        body = command.params["def"]["body"]
        low, high = self._design.box(body)
        self._design.run(choose_edges(self._design, command, self._made))
        new_low, new_high = self._design.box(body)
        grown = [old - new for old, new in zip(low, new_low, strict=True)]
        grown += [new - old for old, new in zip(high, new_high, strict=True)]
        if max(grown) > _MARGIN:
            raise BackendError(
                f"{command.place}MitCAD made a wrong solid of this fillet: it became "
                "larger. Use a smaller radius."
            )
        refuse_broken_wall(self._design, command)

    def _check_places(self, command: Command, body: str) -> None:
        """Measure whether every hole starts on the chosen face.

        ---
        rules: [HOLE-04]
        probes: [PROBE-HOLE-04]
        """
        part = command.drilled
        faces = face_names(self._design, body, part.face, self._made)
        refuse_beside(
            part,
            [
                any(self._distance(body, face, point) < _MARGIN for face in faces)
                for point in point_names(part)
            ],
        )

    def _distance(self, body: str, face: str, point: str) -> float:
        """Return how far a point of the last sketch is from a face."""
        first, second = {"body": body, "face": face}, {"sketch": self._sketch}
        answer = self._design.query("measure", a=first, b={**second, "point": point})
        return answer["between"]["distance"]

    def _remember(self, command: Command) -> None:
        """Keep what we need later to read the names of faces."""
        uid = command.params["uid"]
        if command.shape:
            is_loft = isinstance(command.shape.solid, ir.Loft)
            curves = self._first if is_loft else self._curves
            self._made[uid] = Made(command.shape, curves.segments)
        elif command.layout:
            self._made[uid] = command.layout
        elif command.drilled:
            self._made[uid] = Holes(command.drilled.bores)

    def _draw(self, command: Command) -> None:
        """Draw on the last sketch, or repeat what is there, and remember the curves."""
        if command.name == "sketch.add_constraint":
            constraint = {**command.params["constraint"], "entity": self._last}
            params = {**command.params, "constraint": constraint}
            self._design.run(replace(command, params=params))
            return
        if not command.repeats:
            result = self._design.run(command)
            if command.name == "sketch.add_text":
                self._refuse_other_font(command)
            self._curves.add(command, result["made"])
            self._last = result["made"][-1] if result["made"] else ""
            return
        curves = command.params["entities"] + self._curves.of(command.repeats)
        command = replace(command, params={**command.params, "entities": curves})
        self._curves.add_copies(curves, self._design.run(command)["made"])

    def _refuse_other_font(self, command: Command) -> None:
        """Refuse a font that is not installed; MitCAD takes another one.

        ---
        rules: [TEXT-04]
        probes: [PROBE-TEXT-02]
        """
        (text,) = self._design.query("sketch", uid=self._sketch)["texts"]
        if text["fallback"]:
            raise BackendError(
                f"{command.place}The font {text['font']!r} is not installed. Give the "
                "name of the family, and bold=True for its bold letters."
            )

    def _find_areas(self, command: Command) -> Command:
        """Choose every area of the last sketch.

        ---
        probes: [PROBE-SKETCH-04]
        """
        return complete(command, profiles=self._areas_on(self._sketch))

    def _find_sections(self, command: Command) -> Command:
        """Choose the area of both sketches of a loft.

        ---
        probes: [PROBE-LOFT-02]
        """
        sections = [
            {**section, **area}
            for section in command.params["def"]["sections"]
            for area in self._areas_on(section["sketch"])
        ]
        return complete(command, sections=sections)

    def _areas_on(self, sketch: str) -> list[dict[str, str]]:
        """Return the areas of a sketch, without the holes in its letters.

        ---
        rules: [TEXT-01]
        probes: [PROBE-TEXT-02]
        """
        areas = self._design.query("profiles", sketch=sketch, texts=True)
        return [
            {"sketch": sketch, "region": area["region"]}
            for area in areas
            if area.get("text_ink") or not area.get("text_openings")
        ]

    def _join_areas(self, command: Command) -> None:
        """Make one body of areas that are apart."""
        uid = command.params["uid"]
        made = [body for body in self._design.bodies() if body.startswith(f"{uid}.")]
        if len(made) > 1:
            number = _JOIN_NUMBERS + _number(command)
            self._design.run(join(number, made[0], made[1:]))

    def _check_pieces(self, command: Command, target: str, operation: str) -> None:
        """Warn about new pieces, and make them one body when that is needed.

        MitCAD makes a body of every loose piece after a join, a cut and a split, also
        of the pieces that were loose before. So we remember how many there were. After
        an intersection and a shell it does not tell.

        ---
        architecture: [ARCH-PIECES-01]
        """
        uid = command.params["uid"]
        bodies = self._design.bodies()
        if target not in bodies:
            if command.one_body:
                raise BackendError(NOTHING_LEFT)
            return
        pieces = [body for body in bodies if body.startswith(f"{uid}.")]
        before, after = self._pieces.get(target, 1), 1 + len(pieces)
        if operation == "cut" and before and before < after:
            command.warn_about_pieces(after)
        self._pieces[target] = after if operation in ("join", "cut", "split") else None
        if pieces and (command.one_body or operation == "join"):
            number = _JOIN_NUMBERS + _number(command)
            self._design.run(join(number, target, pieces))


def _is_join(command: Command) -> bool:
    return command.params["def"]["operation"] == "join"


def _number(command: Command) -> int:
    return int(command.params["uid"].removeprefix("F"))
