"""Build and measure models in MitCAD."""

import os
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends.base import NOTHING_LEFT, PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.mitcad.connection import Connection
from cbf.backends.mitcad.translate import join, translate
from cbf.backends.plan import place
from cbf.errors import BackendError

_JOIN_NUMBERS = 100_000
"""Features that join pieces are numbered from here, apart from the translated ones."""


class MitCad(Backend):
    """Build a model in MitCAD.

    Set CBF_MITCAD_CLI when mitcad-cli is not on the PATH.
    """

    design_ending = ".mitcad"

    def __init__(self) -> None:
        self._connection: Connection | None = None
        self._document = ""
        self._pieces: dict[str, int | None] = {}

    def translate(self, node: ir.Node) -> list[Command]:
        return translate(place(node))

    def start(self) -> None:
        program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
        self._connection = Connection(program)
        self._new_document()

    def stop(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def clear(self) -> None:
        self.tool("document_close", discard=True)
        self._new_document()

    def _new_document(self) -> None:
        self._document = self._open().tool("document_create")["document"]
        self._pieces = {}

    def send(self, commands: list[Command]) -> None:
        batch: list[Command] = []
        for command in commands:
            batch.append(command)
            if command.one_body or command.source:
                self._run(batch)
                self._check_pieces(command)
                batch = []
        if batch:
            self._run(batch)

    def _run(self, commands: list[Command]) -> None:
        answer = self.tool(
            "model_command",
            command=[{"cmd": item.name, **item.params} for item in commands],
            timeline="none",
            hints=False,
        )
        if not answer.get("applied") or answer.get("failed_features"):
            problem = answer.get("error") or answer.get("failed_features")
            raise BackendError(f"MitCAD refused the model: {problem}")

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
        bodies = [body["uid"] for body in self.query({"query": "bodies"})]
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
            number = _JOIN_NUMBERS + int(uid.removeprefix("F"))
            self._run([join(number, target, pieces)])

    def measure(self) -> list[Measurement]:
        bodies = self.query({"query": "bodies", "properties": True})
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
        return self._open().picture(
            "model_render",
            document=self._document,
            view="iso",
            size=list(PICTURE_SIZE),
            projection="orthographic",
            background="transparent",
        )

    def _save(self, name: str) -> Path:
        if name.endswith(".step"):
            self.tool("model_export", path=name, format="step", overwrite=True)
        else:
            self.tool("document_save", path=name, overwrite=True)
        return self._open().workspace / name

    def query(self, query: dict[str, Any]) -> Any:
        """Ask MitCAD about the current design."""
        return self.tool("model_query", query=query)["result"]

    def tool(self, name: str, **arguments: Any) -> dict[str, Any]:
        """Call a MitCAD tool for the current design."""
        return self._open().tool(name, document=self._document, **arguments)

    def _open(self) -> Connection:
        if self._connection is None:
            raise BackendError("MitCAD is not started; use `with forge:`.")
        return self._connection
