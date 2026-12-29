"""Talk to SolidCraft through its own Python library."""

import base64
import tempfile
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import NOTHING_LEFT, PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.edges import Edge, find
from cbf.backends.plan import Placed, place
from cbf.backends.solidcraft.merged import MergedFaces
from cbf.backends.solidcraft.names import sides_of
from cbf.backends.solidcraft.translate import join, translate
from cbf.errors import BackendError


class SolidCraft(Backend):
    """Build a model in SolidCraft."""

    design_ending = ".sc"

    def __init__(self) -> None:
        self._session: Any = None
        self._folder: tempfile.TemporaryDirectory | None = None
        self._shapes: dict[str, Placed] = {}
        """The shape that each feature made: the link with the names of SolidCraft."""

    def translate(self, node: ir.Node) -> list[Command]:
        return translate(place(node))

    def start(self) -> None:
        try:
            import solidcraft
        except ImportError as error:
            raise BackendError(
                "Install the SolidCraft library: pip install 'cbf[solidcraft]'."
            ) from error
        self._folder = tempfile.TemporaryDirectory(prefix="cbf-solidcraft-")
        self._session = solidcraft.headless(allow_paths=[self._folder.name])

    def stop(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None
        if self._folder is not None:
            self._folder.cleanup()
            self._folder = None

    def clear(self) -> None:
        self._run(Command("file.new", {}))
        self._shapes = {}

    def send(self, commands: list[Command]) -> None:
        merged = MergedFaces(self._open())
        needs_edges = any(command.finish for command in commands)
        for command in commands:
            if command.finish:
                command = self._find_edges(command, merged)
            if needs_edges and command.name == "solid.combine":
                result = merged.combine(command.params, partial(self._run, command))
            else:
                result = self._run(command)
            if command.shape:
                self._shapes[f"F{result['feature']}"] = command.shape
            pieces = result.get("created_bodies")
            if command.source and pieces:
                command.warn_about_pieces(1 + len(pieces))
            if command.one_body:
                target = command.params["target"]
                if target in result["removed_bodies"]:
                    raise BackendError(NOTHING_LEFT)
                if pieces:
                    self._run(join(target, pieces))

    def _find_edges(self, command: Command, merged: MergedFaces) -> Command:
        """Choose the edges by number, because SolidCraft does not take their names."""
        body = command.params["body"]
        topology = self._open().body_topology(body=body)
        older = merged.older_names(body, [face["name"] for face in topology["faces"]])
        edges = [
            Edge(edge["index"], sides_of(edge["name"], self._shapes, older))
            for edge in topology["edges"]
        ]
        picks = [
            {"body": body, "index": index} for index in find(command.finish, edges)
        ]
        return replace(command, params={**command.params, "edges": picks})

    def _run(self, command: Command) -> dict[str, Any]:
        try:
            return self._open().call_command(id=command.name, params=command.params)
        except Exception as error:
            raise BackendError(
                f"{command.place}SolidCraft {command.name}: {error}"
            ) from error

    def measure(self) -> list[Measurement]:
        bodies = self._open().measure()["bodies"]
        for body in bodies:
            if not body.get("closed"):
                raise BackendError(f"SolidCraft body {body.get('name')} is not closed.")
        return [
            Measurement(
                body["volume_mm3"],
                tuple(body["bbox"]["min"]),
                tuple(body["bbox"]["max"]),
            )
            for body in bodies
        ]

    def picture(self) -> bytes:
        session = self._open()
        width, height = PICTURE_SIZE
        session.screenshot(
            view="iso",
            width=width,
            height=height,
            grid=False,
            axes=False,
            transparent=True,
        )
        return base64.b64decode(session.images[0]["data"])

    def _save(self, name: str) -> Path:
        self._open()
        path = Path(self._folder.name, name)
        is_step = path.suffix == ".step"
        command = "file.export_step" if is_step else "file.save_as"
        self._run(Command(command, {"path": str(path)}))
        return path

    def _open(self) -> Any:
        if self._session is None:
            raise BackendError("SolidCraft is not started; use `with forge:`.")
        return self._session
