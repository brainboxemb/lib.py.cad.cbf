"""Build and measure models in MitCAD.

---
architecture: [ARCH-BACKEND-01]
"""

import os
from pathlib import Path

from cbf import ir
from cbf.backends.base import PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.mitcad.builder import Builder
from cbf.backends.mitcad.connection import Connection
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.translate import translate
from cbf.backends.plan import place
from cbf.errors import BackendError


class MitCad(Backend):
    """Build a model in MitCAD.

    Set CBF_MITCAD_CLI when mitcad-cli is not on the PATH.
    """

    design_ending = ".mitcad"

    def __init__(self) -> None:
        self._connection: Connection | None = None
        self._design: Design | None = None
        self._builder: Builder | None = None

    def translate(self, node: ir.Node) -> list[Command]:
        return translate(place(node))

    def start(self) -> None:
        program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
        self._connection = Connection(program)
        self._new_design()

    def stop(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def clear(self) -> None:
        self.design.tool("document_close", discard=True)
        self._new_design()

    def _new_design(self) -> None:
        self._design = Design(self._connection)
        self._builder = Builder(self._design)

    @property
    def design(self) -> Design:
        """The open design, to ask MitCAD something about it."""
        if self._connection is None:
            raise BackendError("MitCAD is not started; use `with forge:`.")
        return self._design

    def send(self, commands: list[Command]) -> None:
        for command in commands:
            self._builder.run(command)

    def measure(self) -> list[Measurement]:
        bodies = self.design.query("bodies", properties=True)
        for body in bodies:
            if body["kind"] != "solid":
                raise BackendError(f"MitCAD body {body['name']} is not a solid.")
        return [
            Measurement(
                body["volume"], tuple(body["bbox"]["min"]), tuple(body["bbox"]["max"])
            )
            for body in bodies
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
        if name.endswith(".step"):
            self.design.tool("model_export", path=name, format="step", overwrite=True)
        else:
            self.design.tool("document_save", path=name, overwrite=True)
        return self._connection.workspace / name
