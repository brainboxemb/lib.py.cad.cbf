"""Build a model in a design, and find out what only MitCAD knows.

Some commands need an answer first: which edges or areas there are. Others need a look
afterwards: whether a solid fell apart. So every command runs on its own.

---
architecture: [ARCH-BACKEND-01, ARCH-EDGE-01]
"""

from dataclasses import replace

from cbf.backends.base import NOTHING_LEFT, Command
from cbf.backends.edges import Edge, find
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.names import is_smooth, sides_of
from cbf.backends.mitcad.translate import join
from cbf.backends.plan import Placed
from cbf.errors import BackendError, NotSupportedError

_JOIN_NUMBERS = 100_000
"""Features that join pieces are numbered from here, apart from the translated ones."""


class Builder:
    """Runs commands in one design, and remembers what they made."""

    def __init__(self, design: Design) -> None:
        self._design = design
        self._pieces: dict[str, int | None] = {}
        self._shapes: dict[str, Placed] = {}
        """The shape that each feature made: the link with the names of MitCAD."""

    def run(self, command: Command) -> None:
        """Run one command, with what it needs before and after it."""
        if command.shape:
            self._shapes[command.params["uid"]] = command.shape
        match command.params["def"]["type"]:
            case "extrude":
                self._design.run(self._find_areas(command))
                self._join_areas(command)
            case "fillet" | "chamfer" if command.finish:
                self._design.run(self._find_edges(command))
            case "combine" if command.one_body or command.source:
                self._design.run(command)
                self._check_pieces(command)
            case _:
                self._design.run(command)

    def _find_areas(self, command: Command) -> Command:
        """Choose every area of the last sketch.

        ---
        probes: [PROBE-SKETCH-04]
        """
        sketch = f"F{_number(command) - 1}"
        areas = self._design.query("profiles", sketch=sketch)
        profiles = [{"sketch": sketch, "region": area["region"]} for area in areas]
        return _with(command, profiles=profiles)

    def _join_areas(self, command: Command) -> None:
        """Make one body of areas that are apart."""
        uid = command.params["uid"]
        made = [body for body in self._design.bodies() if body.startswith(f"{uid}.")]
        if len(made) > 1:
            number = _JOIN_NUMBERS + _number(command)
            self._design.run(join(number, made[0], made[1:]))

    def _find_edges(self, command: Command) -> Command:
        """Choose the edges by the names that they have at this moment.

        An edge that is already smooth is refused, as SolidCraft does.

        ---
        rules: [EDGE-07]
        """
        body = command.params["def"]["body"]
        merged = {
            name: face["names"]
            for face in self._design.query("faces", body=body)
            for name in face["names"]
        }
        edges = [
            Edge(row["name"], sides_of(row["name"], self._shapes, merged))
            for row in self._design.query("edges", body=body)
        ]
        found = find(command.finish, edges)
        if any(is_smooth(edge) for edge in edges if edge.key in found):
            raise BackendError(
                f"{command.place}An edge is smooth, because an earlier fillet "
                "made it, so there is nothing to round or cut off."
            )
        if not command.finish.tangent_chain:
            self._refuse_other_edges(command, found)
        return _with(command, edges=found)

    def _refuse_other_edges(self, command: Command, found: list[str]) -> None:
        """Refuse a fillet that would round more edges than the model chose.

        MitCAD always goes on along a smooth chain, and has no setting to stop it.

        ---
        rules: [EDGE-06]
        probes: [PROBE-FILLET-02]
        """
        body = command.params["def"]["body"]
        chains = self._design.query("tangent_chains", body=body)["chains"]
        others = {
            edge for chain in chains if set(chain) & set(found) for edge in chain
        } - set(found)
        if others:
            raise NotSupportedError(
                f"{command.place}MitCAD would also change {len(others)} edges that run "
                "on smoothly from the chosen ones. Choose those edges too, or allow it "
                "with tangent_chain=True."
            )

    def _check_pieces(self, command: Command) -> None:
        """Warn about new pieces, and make them one body when that is needed.

        MitCAD makes a body of every loose piece after a join and a cut, also of the
        pieces that were loose before. So we remember how many there were. After an
        intersection it does not tell.

        ---
        architecture: [ARCH-PIECES-01]
        """
        uid, definition = command.params["uid"], command.params["def"]
        target, operation = definition["target"], definition["operation"]
        bodies = self._design.bodies()
        if target not in bodies:
            if command.one_body:
                raise BackendError(NOTHING_LEFT)
            return
        pieces = [body for body in bodies if body.startswith(f"{uid}.")]
        before, after = self._pieces.get(target, 1), 1 + len(pieces)
        if operation == "cut" and before and before < after:
            command.warn_about_pieces(after)
        self._pieces[target] = None if operation == "intersect" else after
        if command.one_body and pieces:
            number = _JOIN_NUMBERS + _number(command)
            self._design.run(join(number, target, pieces))


def _number(command: Command) -> int:
    return int(command.params["uid"].removeprefix("F"))


def _with(command: Command, **details: object) -> Command:
    """Return a command with something in its definition filled in."""
    definition = {**command.params["def"], **details}
    return replace(command, params={**command.params, "def": definition})
