"""Talk to SolidCraft through its own Python library."""

import base64
import tempfile
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import NOTHING_LEFT, PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.plan import place
from cbf.backends.solidcraft.translate import join, translate
from cbf.errors import BackendError


class SolidCraft(Backend):
    """Build a model in SolidCraft."""

    design_ending = ".sc"

    def __init__(self) -> None:
        self._session: Any = None
        self._folder: tempfile.TemporaryDirectory | None = None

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

    def send(self, commands: list[Command]) -> None:
        for command in commands:
            result = self._run(command)
            pieces = result["created_bodies"]
            if command.source and pieces:
                command.warn_about_pieces(1 + len(pieces))
            if command.one_body:
                target = command.params["target"]
                if target in result["removed_bodies"]:
                    raise BackendError(NOTHING_LEFT)
                if pieces:
                    self._run(join(target, pieces))

    def _run(self, command: Command) -> dict[str, Any]:
        try:
            return self._open().call_command(id=command.name, params=command.params)
        except Exception as error:
            raise BackendError(f"SolidCraft {command.name}: {error}") from error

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
