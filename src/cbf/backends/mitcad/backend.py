"""Build and measure models in MitCAD.

---
architecture: [ARCH-BACKEND-01]
complexity: medium
reason: A list of short methods, one for everything that a backend offers.
"""

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import (
    PICTURE_SIZE,
    SAVE_IT_YOURSELF,
    Backend,
    Command,
    Measurement,
)
from cbf.backends.configurations import translate_each
from cbf.backends.messages import Message
from cbf.backends.mitcad.builder import Builder
from cbf.backends.mitcad.configurations import configure
from cbf.backends.mitcad.connection import Connection
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.messages import ReadAlong
from cbf.backends.mitcad.translate import translate
from cbf.backends.parameters import Notation
from cbf.errors import BackendError, NotSupportedError


class MitCad(Backend):
    """Build a model in MitCAD, in one of its own or in one that is already open.

    Set CBF_MITCAD_CLI when mitcad-cli is not on the PATH.

    ---
    api: [API-MITCAD]
    architecture: [ARCH-BACKEND-01]
    """

    design_ending = ".mitcad"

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
        self._connection: Any = None
        self._design: Design | None = None
        self._builder: Builder | None = None

    @property
    def is_own(self) -> bool:
        return self._given is None

    def translate(self, node: ir.Node) -> list[Command]:
        notation = Notation("add_parameter", "value", separator="; ")
        return translate_each(
            node,
            lambda model: translate(self.plan(model)),
            self.units,
            notation,
            configure,
        )

    def start(self) -> None:
        if self._given is not None:
            self._connection = ReadAlong.wrap(self._given, self._listener)
            return
        self._connection = ReadAlong.wrap(self._connect(), self._listener)
        self._use(Design.create(self._connection))

    def _connect(self) -> Any:
        """Start a MitCAD of our own."""
        return Connection(os.environ.get("CBF_MITCAD_CLI", "mitcad-cli"))

    def stop(self) -> None:
        if self._connection is not None and self._given is None:
            self._connection.close()
        self._connection = None
        self._design = None

    def clear(self) -> None:
        if self._connection is not None and self._given is not None:
            self._use(Design.find_new(self._connection))
            return
        self.design.tool("document_close", discard=True)
        self._use(Design.create(self._connection))

    def _use(self, design: Design) -> None:
        self._design = design
        self._builder = Builder(design)

    @property
    def design(self) -> Design:
        """The open design, to ask MitCAD something about it."""
        if self._design is None:
            raise BackendError("MitCAD is not started; use `with forge:`.")
        return self._design

    def send(self, commands: list[Command]) -> None:
        """Run the commands. MitCAD reads sizes as millimeters in every design.

        ---
        architecture: [ARCH-UNITS-01]
        probes: [PROBE-UNITS-02]
        """
        design = self.design
        for command in commands:
            self._builder.run(command)
        if self.units != "mm":
            design.run(Command("set_units", {"length": self.units}))

    def activate(self, name: str) -> None:
        self.design.run(Command("apply_configuration", {"name": name}))

    def measure(self) -> list[Measurement]:
        """Measure the bodies as they are placed; "bodies" has every part only once.

        ---
        rules: [COMPONENT-02]
        probes: [PROBE-COMPONENT-02]
        """
        for body in self.design.query("bodies"):
            if body["kind"] != "solid":
                raise BackendError(f"MitCAD body {body['name']} is not a solid.")
        densities = {
            component: material["density"]
            for material in self.design.query("materials")
            for component in material["components"]
        }
        return [
            self.measurement(
                body["volume"],
                body["bbox"]["min"],
                body["bbox"]["max"],
                densities.get(body["component"]),
            )
            for body in self.design.query("instances", properties=True)
        ]

    def picture(self) -> bytes:
        return self._connection.picture(
            "model_render",
            document=self.design.document,
            view="iso",
            size=list(PICTURE_SIZE),
            projection="orthographic",
            background="transparent",
        )

    def _save(self, name: str) -> Path:
        if self._given is not None:
            raise NotSupportedError(SAVE_IT_YOURSELF)
        if name.endswith(".step"):
            self.design.tool("model_export", path=name, format="step", overwrite=True)
        else:
            self.design.tool("document_save", path=name, overwrite=True)
        return self._connection.workspace / name
