"""Follow faces that become one, because SolidCraft then forgets one of the names.

SolidCraft gives a point on every face before two bodies are combined. Afterwards it
tells which face is at that point.

---
architecture: [ARCH-EDGE-01]
probes: [PROBE-EDGE-04]
"""

import math
from collections.abc import Callable
from itertools import batched
from typing import Any

from cbf.backends.base import Command
from cbf.backends.brackets import split
from cbf.backends.solidcraft.patterns import number_of
from cbf.ir import Frame

_MARGIN = 1e-6
_MOST_POINTS = 256
"""SolidCraft takes no more points than this at once."""

type Point = list[float]


def combinations_to_follow(commands: list[Command]) -> set[int]:
    """Return the numbers of the commands after which an edge of the result is chosen.

    We go back from the last command, and remember which bodies end up in a body with
    a chosen edge.

    ---
    rules: [EDGE-05]
    """
    found, bodies = set(), set()
    for number, command in reversed(list(enumerate(commands))):
        params = command.params
        if command.finish or command.hollow or command.tilted:
            bodies.add(params["body"])
        elif command.name == "solid.combine" and params["target"] in bodies:
            found.add(number)
            bodies.update(params["tools"])
        elif command.changes and command.changes.body in bodies:
            found.add(number)
        elif bodies.intersection(params.get("body_names", ())):  # Copies of a pattern.
            bodies.update(params["bodies"])
    return found


class MergedFaces:
    """The faces that became one with another face, in one design."""

    def __init__(self, session: Any) -> None:
        self._session = session
        self._found: dict[str, tuple[str, Point]] = {}
        """By old name: the name of the new face, and a point on it."""

    def combine(self, params: dict[str, Any], run: Callable[[], Any]) -> dict[str, Any]:
        """Run a command that combines bodies, and remember the faces that became one.

        ---
        rules: [EDGE-05]
        """
        target = params["target"]
        points, outsides = {}, {}
        for body in (target, *params["tools"]):
            faces = self._session.body_topology(body=body)["faces"]
            here = {face["name"]: face["point"] for face in faces}
            points |= here
            # A tool that cuts leaves its faces inside out.
            sign = -1 if body != target and params["operation"] == "cut" else 1
            for name, face in self._faces_at(body, here).items():
                outsides[name] = [sign * value for value in face["normal"]]
        result = run()
        if target not in result["removed_bodies"]:
            for name, face in self._faces_at(target, points).items():
                is_other = split(face["face"], "#")[0] != split(name, "#")[0]
                away = math.dist(outsides.get(name, face["normal"]), face["normal"])
                if is_other and away < _MARGIN:
                    self._found[name] = (face["face"], points[name])
        return result

    def repeat(self, command: Command, run: Callable[[], Any]) -> dict[str, Any]:
        """Let a pattern repeat features, and find the faces of every copy.

        SolidCraft loses the names of a copy of more shapes at once, and numbers a
        pattern of a pattern in its own way. We know where every copy is, so we look
        there.

        ---
        rules: [EDGE-05, PATTERN-03]
        probes: [PROBE-PATTERN-07]
        """
        body, layout = command.changes.body, command.layout
        faces = self._session.body_topology(body=body)["faces"]
        points = {name: point for name, (_, point) in self._found.items()}
        points |= {face["name"]: face["point"] for face in faces}
        first = {
            name: Frame(origin=tuple(points[name]))
            for name in self._faces_at(body, points)
            if "blend(" not in name  # SolidCraft names those after the copies.
        }
        result = run()
        there = {
            f"{name}@F{result['feature']}.{number_of(layout, place)}": (name, point)
            for place in layout.places[1:]
            for name, frame in first.items()
            for point in [[*map(float, layout.put(frame, place).origin)]]
        }
        if body in result["removed_bodies"]:
            return result
        at = self._faces_at(body, {copy: point for copy, (_, point) in there.items()})
        for copy, face in at.items():
            name, point = there[copy]
            if face["face"] not in (copy, name):
                self._found[copy] = (face["face"], point)
        return result

    def displace(self, command: Command, run: Callable[[], Any]) -> dict[str, Any]:
        """Scale or move a body, and take the points that we remember along.

        ---
        rules: [SCALE-03]
        """
        if not self._found:
            return run()
        (body,) = command.params["bodies"]
        points = {old: point for old, (_, point) in self._found.items()}
        here = self._faces_at(body, points)
        result = run()
        for old in here:
            face, point = self._found[old]
            self._found[old] = (
                face,
                _displaced(point, command.numbers or command.params),
            )
        return result

    def older_names(self, body: str, faces: list[str]) -> dict[str, list[str]]:
        """Return the names that a face had before others became one with it.

        When such a face was split later, every piece has them.
        """
        at_point = self._faces_at(
            body, {old: point for old, (_, point) in self._found.items()}
        )
        older: dict[str, list[str]] = {}
        for old, (new, _) in self._found.items():
            pieces = {face for face in faces if split(face, "#")[0] == new}
            if old in at_point:
                pieces.add(at_point[old]["face"])
            for piece in pieces:
                older.setdefault(piece, []).append(old)
        return older

    def _faces_at(self, body: str, points: dict[str, Point]) -> dict[str, Any]:
        """Ask which face is at each point; a point that is on no face is left out."""
        found = {}
        for some in batched(points.items(), _MOST_POINTS):
            answer = self._session.call_command(
                id="inspect.classify_points",
                params={"body": body, "points": [point for _, point in some]},
            )
            for (name, _), face in zip(some, answer["results"], strict=True):
                if face["class"] == "on":
                    found[name] = face
        return found


def _displaced(point: Point, params: dict[str, Any]) -> Point:
    """Return where a point is after a scale or a move."""
    if "matrix" in params:
        rows = params["matrix"][:3]
        return [
            sum(a * b for a, b in zip(row, (*point, 1.0), strict=True)) for row in rows
        ]
    if "translate" in params:
        return [
            here + far for here, far in zip(point, params["translate"], strict=True)
        ]
    factors = params.get("factors") or [params["factor"]] * 3
    return [
        fixed + (here - fixed) * factor
        for here, fixed, factor in zip(point, params["origin"], factors, strict=True)
    ]
