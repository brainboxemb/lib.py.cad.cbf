"""Build a model in a design, and find out what only SolidCraft knows.

---
architecture: [ARCH-BACKEND-01, ARCH-EDGE-01]
complexity: high
reason: It answers what a command needs before it runs, and checks what it made.
"""

import re
from dataclasses import replace
from functools import partial
from typing import Any

from cbf import ir
from cbf.backends.base import CUTS_NOTHING, NOTHING_LEFT, SPLITS_NOTHING, Command
from cbf.backends.curves import Curves
from cbf.backends.edges import Edge, Holes, Known, Made, Side, find, find_open
from cbf.backends.holes import refuse_beside
from cbf.backends.plan import Drilled
from cbf.backends.solidcraft.components import Numbers
from cbf.backends.solidcraft.materials import Materials
from cbf.backends.solidcraft.merged import MergedFaces
from cbf.backends.solidcraft.names import faces_of, sides_of, wedge_sides
from cbf.backends.solidcraft.translate import cut, join
from cbf.backends.tilting import find_tilted
from cbf.errors import BackendError


class Builder:
    """Runs commands in one design, and remembers what they made."""

    def __init__(self, session: Any) -> None:
        self._session = session
        self._merged = MergedFaces(session)
        self._made: dict[str, Known] = {}
        """What each feature made: the link with the names of SolidCraft."""
        self._curves = Curves()
        """What is drawn on the last sketch."""
        self._first = Curves()
        """What is drawn on the sketch before it, which a loft starts with."""
        self._waiting: list[str] = []
        """Bodies that the last of a row of cuts has to cut away."""
        self._numbers = Numbers()
        self._materials = Materials(partial(call, session), self._numbers)

    def run(self, command: Command, follows_faces: bool) -> None:
        """Run one command, with what it needs before and after it.

        `follows_faces` asks SolidCraft a lot, so use it only when it is needed.
        """
        if command.name.startswith("material."):
            self._materials.run(command)
            return
        command = self._prepare(command)
        if command.cuts and (self._waiting or not command.cuts.is_last):
            self._cut(command)
            return
        run = partial(call, self._session, command)
        if command.halved:
            self._split(command)
            return
        if follows_faces and command.changes:
            result = self._merged.repeat(command, run)
        elif follows_faces:
            result = self._merged.combine(command.params, run)
        elif command.name in ("solid.scale", "solid.move"):
            result = self._merged.displace(command, run)
        else:
            result = call(self._session, self._numbers.fill_in(command))
        self._remember(command, result)
        params = command.params
        is_direct_join = params.get("operation") == "join" and "targets" in params
        if params.get("operation") in ("cut", "intersect") or is_direct_join:
            _refuse_miss(command, result)
            target = params.get("target") or params["targets"][0]
            self._check_pieces(command, result, target)
        elif command.changes:
            _refuse_miss(command, result)
            self._check_pieces(command, result, command.changes.body)
        elif command.drilled:
            self._check_pieces(command, result, *command.params["targets"])
        elif command.hollow or command.tilted:
            self._check_pieces(command, result, command.params["body"])

    def _cut(self, command: Command) -> None:
        """Cut with a shape while others follow.

        When a cut splits the solid, a next one would miss a piece. So then all cuts
        from there on are one combine.

        ---
        architecture: [ARCH-CUT-01]
        probes: [PROBE-CUT-01]
        """
        cuts = command.cuts
        if not self._waiting:
            result = call(self._session, command)
            if not result["created_bodies"] and not result["removed_bodies"]:
                self._remember(command, result)
                return
            undo = Command("timeline.delete", {"feature": result["feature"]})
            call(self._session, undo)
        name = f"{cuts.body} tool {len(self._waiting) + 1}"
        params = {key: item for key, item in command.params.items() if key != "targets"}
        params |= {"operation": "new", "body_name": name}
        if "profiles" in params:
            params["touching"] = "one_body"
        made = replace(command, params=params)
        self._remember(made, call(self._session, made))
        self._waiting.append(name)
        if cuts.is_last:
            combine = replace(cut(cuts.body, self._waiting), source=command.source)
            self._waiting = []
            result = call(self._session, combine)
            combine = replace(combine, one_body=command.one_body)
            self._check_pieces(combine, result, cuts.body)

    def _split(self, command: Command) -> None:
        """Split a body, and keep the pieces on one side under the name of that body.

        SolidCraft can keep one piece itself, but refuses a side of more pieces. So we
        remove what is on the other side.

        ---
        rules: [SPLIT-01, SPLIT-03]
        probes: [PROBE-SPLIT-03]
        """
        part, body = command.halved, command.params["body"]
        try:
            made = call(self._session, command)["created_bodies"]
        except BackendError as error:
            if "does not cut" in str(error):
                raise BackendError(f"{command.place}{SPLITS_NOTHING}") from error
            raise
        kept, others = [], []
        for one in self._session.measure()["bodies"]:
            if one["name"] in (body, *made):
                away = zip(part.normal, one["center_of_mass"], part.origin, strict=True)
                is_positive = sum(n * (here - on) for n, here, on in away) > 0
                side = kept if is_positive == part.is_positive else others
                side.append(one["name"])
        first, *rest = kept
        if first != body:  # A name is only free again while nothing removed uses it.
            others[others.index(body)] = other = f"{body} other side"
            self._also(command, "body.rename", {"body": body, "name": other})
            self._also(command, "body.rename", {"body": first, "name": body})
        self._also(command, "solid.remove", {"bodies": others})
        if rest and command.one_body:
            call(self._session, join(body, rest, command.source))

    def _also(self, command: Command, name: str, params: dict[str, Any]) -> None:
        """Run another command for the same line of the model."""
        call(self._session, Command(name, params, source=command.source))

    def _prepare(self, command: Command) -> Command:
        """Fill in what only SolidCraft knows, just before the command runs."""
        if command.finish:
            command = self._find_edges(command)
        if command.hollow:
            command = self._find_open_faces(command)
        if command.tilted:
            command = self._find_tilted_faces(command)
        if command.drilled:
            self._check_places(command.drilled, *command.params["targets"])
        if command.repeats:
            curves = self._curves.of(command.repeats)
            command = replace(command, params={**command.params, "entities": curves})
        return command

    def _remember(self, command: Command, result: dict[str, Any]) -> None:
        """Keep what we need later to read the names of faces."""
        self._numbers.remember(command, result)
        if command.name == "sketch.create":
            self._first, self._curves = self._curves, Curves()
        if command.name == "sketch.text":
            _refuse_missing_letters(command, result)
        elif command.draws:
            # A slot and a polygon also draw construction lines, and then name the rest.
            curves = result.get("curves", result["created"]["curves"])
            self._curves.add(command, curves)
        if command.repeats:
            self._curves.add_copies(command.params["entities"], self._last_curves())
        if command.layout:
            self._made[f"F{result['feature']}"] = command.layout
        elif command.shape:
            named = Made(command.shape, self._named_parts(command))
            self._made[f"F{result['feature']}"] = named
        elif command.drilled:
            self._made[f"F{result['feature']}"] = Holes(command.drilled.bores)

    def _named_parts(self, command: Command) -> dict[str, str]:
        """Return the names that we know for what the program numbers."""
        solid = command.shape.solid
        if isinstance(solid, ir.TaperedBox):
            body = command.params["body_name"]
            return wedge_sides(self._session.body_topology(body=body)["faces"])
        curves = self._first if isinstance(solid, ir.Loft) else self._curves
        return curves.segments

    def _last_curves(self) -> list[str]:
        """Ask for the curves of the last pattern or mirror on the open sketch.

        A mirror also draws a construction line, which is no part of the drawing.
        SolidCraft only counts them in its answer when there are more than 20.

        ---
        probes: [PROBE-PATTERN-03, PROBE-MIRROR-03]
        """
        sketch = call(self._session, Command("sketch.inspect", {}))
        curves = [
            curve["id"] for curve in sketch["curves"] if not curve.get("construction")
        ]
        return curves[self._curves.count :]

    def _find_open_faces(self, command: Command) -> Command:
        """Choose the faces that are taken away, by their names at this moment.

        ---
        rules: [SHELL-02]
        """
        body = command.params["body"]
        faces, _ = self._look_at(body)
        found = find_open(command.hollow, faces)
        return replace(command, params={**command.params, "faces": found})

    def _find_edges(self, command: Command) -> Command:
        """Choose the edges by number, because SolidCraft does not take their names."""
        body = command.params["body"]
        _, edges = self._look_at(body)
        picks = [
            {"body": body, "index": index} for index in find(command.finish, edges)
        ]
        return replace(command, params={**command.params, "edges": picks})

    def _find_tilted_faces(self, command: Command) -> Command:
        """Choose the faces that a draft tilts, and to which side of the fixed plane.

        ---
        rules: [DRAFT-01, DRAFT-02]
        """
        part, params = command.tilted, command.params
        found, away = find_tilted(part, *self._look_at(params["body"]))
        neutral = {**params["neutral"], "normal": list(away)}
        return replace(command, params={**params, "faces": found, "neutral": neutral})

    def _look_at(self, body: str) -> tuple[dict[str, Side], list[Edge]]:
        """Return the faces of a body by name, and its edges, as they are now."""
        topology = self._session.body_topology(body=body)
        names = [face["name"] for face in topology["faces"]]
        older = self._merged.older_names(body, names)
        sharp = self._sharp_edges(body)
        edges = [
            Edge(
                edge["index"],
                sides_of(edge["name"], self._made, older),
                is_smooth=edge["index"] not in sharp,
                points=tuple(tuple(edge[end]) for end in ("start", "mid", "end")),
            )
            for edge in topology["edges"]
        ]
        return {name: faces_of(name, self._made, older) for name in names}, edges

    def _sharp_edges(self, body: str) -> set[int]:
        """Ask for the edges whose faces meet at an angle; it answers by selecting.

        ---
        rules: [EDGE-07]
        probes: [PROBE-SMOOTH-01]
        """
        params = {"body": body, "angle_deg": 1}
        call(self._session, Command("select.sharp_edges", params))
        selection = call(self._session, Command("selection.get", {"detail": False}))
        call(self._session, Command("select.clear", {}))
        return {item["index"] for item in selection["items"]}

    def _check_places(self, part: Drilled, body: str) -> None:
        """Ask whether every hole starts on a face of the body.

        ---
        rules: [HOLE-04]
        probes: [PROBE-HOLE-03]
        """
        params = {"body": body, "points": part.places}
        answer = call(self._session, Command("inspect.classify_points", params))
        refuse_beside(part, [one["class"] == "on" for one in answer["results"]])

    def _check_pieces(
        self, command: Command, result: dict[str, Any], target: str
    ) -> None:
        """Warn about new pieces, and make them one body when that is needed.

        ---
        architecture: [ARCH-PIECES-01]
        """
        pieces = result["created_bodies"]
        changes = command.changes
        operation = changes.operation if changes else command.params.get("operation")
        if pieces and operation != "join":
            command.warn_about_pieces(1 + len(pieces))
        if command.one_body or operation == "join":
            if target in result["removed_bodies"]:
                raise BackendError(NOTHING_LEFT)
            if pieces:
                call(self._session, join(target, pieces))


def _refuse_miss(command: Command, result: dict[str, Any]) -> None:
    """Refuse an opening that cuts nothing, or a pattern of which no copy does.

    SolidCraft only gives a warning.

    ---
    rules: [THROUGH-04]
    probes: [PROBE-THROUGH-01, PROBE-PATTERN-05]
    """
    warning = result.get("warning") or ""
    if command.changes:  # As in "2 of 2 cut copies remove no material".
        misses = re.match(r"(\d+) of \1 cut copies remove no material", warning)
    else:
        is_opening = command.shape and isinstance(command.shape.solid, ir.Through)
        misses = is_opening and "removes no material" in warning
    if misses:
        raise BackendError(f"{command.place}{CUTS_NOTHING}")


def _refuse_missing_letters(command: Command, result: dict[str, Any]) -> None:
    """Refuse a letter that the font does not have; SolidCraft draws another sign.

    ---
    rules: [TEXT-04]
    probes: [PROBE-TEXT-01]
    """
    if warnings := result.get("warnings"):
        raise BackendError(f"{command.place}{' '.join(warnings)}")


def call(session: Any, command: Command) -> dict[str, Any]:
    """Run a command, and put the line of the model before its message."""
    try:
        return session.call_command(id=command.name, params=command.params)
    except Exception as error:
        message = f"{command.place}SolidCraft {command.name}: {error}"
        raise BackendError(message) from error
