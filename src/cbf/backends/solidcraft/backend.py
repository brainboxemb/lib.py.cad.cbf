"""Talk to SolidCraft through its own Python library.

---
architecture: [ARCH-BACKEND-01]
"""

import base64
import tempfile
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.plan import place
from cbf.backends.solidcraft.builder import Builder, call
from cbf.backends.solidcraft.translate import translate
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
        call(self._open(), Command("file.new", {}))

    def send(self, commands: list[Command]) -> None:
        needs_edges = any(command.finish for command in commands)
        builder = Builder(self._open(), follows_faces=needs_edges)
        for command in commands:
            builder.run(command)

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
        call(self._open(), Command(command, {"path": str(path)}))
        return path

    def _open(self) -> Any:
        if self._session is None:
            raise BackendError("SolidCraft is not started; use `with forge:`.")
        return self._session
