"""Build a model in a design, and find out what only SolidCraft knows.

---
architecture: [ARCH-BACKEND-01, ARCH-EDGE-01]
"""

from dataclasses import replace
from functools import partial
from typing import Any

from cbf.backends.base import NOTHING_LEFT, Command
from cbf.backends.edges import Edge, find
from cbf.backends.plan import Placed
from cbf.backends.solidcraft.merged import MergedFaces
from cbf.backends.solidcraft.names import sides_of
from cbf.backends.solidcraft.translate import join
from cbf.errors import BackendError


class Builder:
    """Runs commands in one design, and remembers what they made.

    `follows_faces` is only needed when edges are chosen, because it asks SolidCraft
    a lot.
    """

    def __init__(self, session: Any, follows_faces: bool) -> None:
        self._session = session
        self._merged = MergedFaces(session)
        self._follows_faces = follows_faces
        self._shapes: dict[str, Placed] = {}
        """The shape that each feature made: the link with the names of SolidCraft."""

    def run(self, command: Command) -> None:
        """Run one command, with what it needs before and after it."""
        if command.finish:
            command = self._find_edges(command)
        if self._follows_faces and command.name == "solid.combine":
            run = partial(call, self._session, command)
            result = self._merged.combine(command.params, run)
        else:
            result = call(self._session, command)
        if command.shape:
            self._shapes[f"F{result['feature']}"] = command.shape
        if command.source or command.one_body:
            self._check_pieces(command, result)

    def _find_edges(self, command: Command) -> Command:
        """Choose the edges by number, because SolidCraft does not take their names."""
        body = command.params["body"]
        topology = self._session.body_topology(body=body)
        older = self._merged.older_names(
            body, [face["name"] for face in topology["faces"]]
        )
        edges = [
            Edge(edge["index"], sides_of(edge["name"], self._shapes, older))
            for edge in topology["edges"]
        ]
        picks = [
            {"body": body, "index": index} for index in find(command.finish, edges)
        ]
        return replace(command, params={**command.params, "edges": picks})

    def _check_pieces(self, command: Command, result: dict[str, Any]) -> None:
        """Warn about new pieces, and make them one body when that is needed.

        ---
        architecture: [ARCH-PIECES-01]
        """
        pieces = result["created_bodies"]
        if command.source and pieces:
            command.warn_about_pieces(1 + len(pieces))
        if command.one_body:
            target = command.params["target"]
            if target in result["removed_bodies"]:
                raise BackendError(NOTHING_LEFT)
            if pieces:
                call(self._session, join(target, pieces))


def call(session: Any, command: Command) -> dict[str, Any]:
    """Run a command, and put the line of the model before its message."""
    try:
        return session.call_command(id=command.name, params=command.params)
    except Exception as error:
        message = f"{command.place}SolidCraft {command.name}: {error}"
        raise BackendError(message) from error
