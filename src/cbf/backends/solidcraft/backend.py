"""Talk to SolidCraft through its own Python library.

---
architecture: [ARCH-BACKEND-01]
complexity: medium
reason: A list of short methods, one for everything that a backend offers.
"""

import base64
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import (
    NOT_NEW,
    PICTURE_SIZE,
    SAVE_IT_YOURSELF,
    Backend,
    Command,
    Measurement,
)
from cbf.backends.configurations import translate_each
from cbf.backends.messages import Message
from cbf.backends.parameters import Notation
from cbf.backends.solidcraft.builder import Builder, call
from cbf.backends.solidcraft.configurations import configure
from cbf.backends.solidcraft.materials import density_of
from cbf.backends.solidcraft.merged import combinations_to_follow
from cbf.backends.solidcraft.messages import ReadAlong
from cbf.backends.solidcraft.translate import translate
from cbf.errors import BackendError, NotSupportedError


class SolidCraft(Backend):
    """Build a model in SolidCraft, in one of its own or in one that is already open.

    ---
    api: [API-SOLIDCRAFT]
    architecture: [ARCH-BACKEND-01]
    """

    design_ending = ".sc"

    def __init__(
        self,
        units: str = "mm",
        session: Any = None,
        on_message: Callable[[Message], None] | None = None,
    ) -> None:
        super().__init__(units)
        self._given = session
        """The session of the caller, which we never close."""
        self._listener = on_message
        self._session: Any = None
        self._folder: tempfile.TemporaryDirectory | None = None

    @property
    def is_own(self) -> bool:
        return self._given is None

    def translate(self, node: ir.Node) -> list[Command]:
        notation = Notation("parameters.add", "expression", separator=", ")
        return translate_each(
            node,
            lambda model: translate(self.plan(model)),
            self.units,
            notation,
            configure,
        )

    def start(self) -> None:
        session = self._connect() if self._given is None else self._given
        self._session = ReadAlong.wrap(session, self._listener)

    def _connect(self) -> Any:
        """Start a SolidCraft of our own."""
        try:
            import solidcraft
        except ImportError as error:
            missing = "Install the SolidCraft library: pip install 'cbf[solidcraft]'."
            raise BackendError(missing) from error
        self._folder = tempfile.TemporaryDirectory(prefix="cbf-solidcraft-")
        return solidcraft.headless(allow_paths=[self._folder.name])

    def stop(self) -> None:
        if self._session is not None and self._given is None:
            self._session.close()
        self._session = None
        if self._folder is not None:
            self._folder.cleanup()
            self._folder = None

    def clear(self) -> None:
        if self._given is None:
            call(self._open(), Command("file.new", {}))
        else:
            self._prepare_given_design()

    def _prepare_given_design(self) -> None:
        """Refuse a design that can hold work of the user, and set it to mm.

        SolidCraft reads a size in the unit of the design, and we send millimeters.
        After the build the design gets the unit of the model.

        ---
        rules: [OPEN-01]
        probes: [PROBE-OPEN-01]
        """
        design = call(self._open(), Command("document.inspect", {}))
        if design["path"] or design["dirty"] or design["redo"]:
            raise BackendError(NOT_NEW.format(design["name"]))
        if design["units"] != "mm":
            self._set_units("mm")

    def _set_units(self, units: str) -> None:
        """Choose how SolidCraft shows the design, and reads the sizes that we send.

        ---
        architecture: [ARCH-UNITS-01]
        probes: [PROBE-OPEN-01, PROBE-UNITS-01]
        """
        call(self._open(), Command("document.units", {"units": units}))

    def send(self, commands: list[Command]) -> None:
        builder = Builder(self._open())
        followed = combinations_to_follow(commands)
        for number, command in enumerate(commands):
            builder.run(command, follows_faces=number in followed)
        if self.units != "mm":
            self._set_units(self.units)

    def activate(self, name: str) -> None:
        chosen = Command("config.activate", {"row": name, "reply": "short"})
        errors = call(self._open(), chosen)["errors"]
        if errors:
            raise BackendError(f"SolidCraft cannot build it: {errors}")

    def measure(self) -> list[Measurement]:
        bodies = self._open().measure()["bodies"]
        for body in bodies:
            if not body.get("closed"):
                raise BackendError(f"SolidCraft body {body.get('name')} is not closed.")
        found = [
            (body["volume_mm3"], body["bbox"], density_of(body)) for body in bodies
        ]
        return [
            self.measurement(volume, box["min"], box["max"], density)
            for volume, box, density in found
        ]

    def picture(self) -> bytes:
        session = self._open()
        width, height = PICTURE_SIZE
        plain = {"grid": False, "axes": False, "transparent": True}
        session.screenshot(view="iso", width=width, height=height, **plain)
        return base64.b64decode(session.images[0]["data"])

    def _save(self, name: str) -> Path:
        self._open()
        if self._folder is None:
            raise NotSupportedError(SAVE_IT_YOURSELF)
        path = Path(self._folder.name, name)
        is_step = path.suffix == ".step"
        command = "file.export_step" if is_step else "file.save_as"
        call(self._open(), Command(command, {"path": str(path)}))
        return path

    def _open(self) -> Any:
        if self._session is None:
            raise BackendError("SolidCraft is not started; use `with forge:`.")
        return self._session
