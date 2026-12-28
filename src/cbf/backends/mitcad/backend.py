"""Build and measure models in MitCAD."""

import os
from typing import Any

from cbf import ir
from cbf.backends.base import NOT_ONE_BODY, PICTURE_SIZE, Backend, Command, Measurement
from cbf.backends.mitcad.connection import Connection
from cbf.backends.mitcad.translate import translate
from cbf.backends.plan import place
from cbf.errors import BackendError


class MitCad(Backend):
    """Build a model in MitCAD.

    Set CBF_MITCAD_CLI when mitcad-cli is not on the PATH.
    """

    def __init__(self) -> None:
        self._connection: Connection | None = None
        self._document = ""

    def translate(self, node: ir.Node) -> list[Command]:
        return translate(place(node))

    def start(self) -> None:
        program = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
        self._connection = Connection(program)
        self._document = self._connection.tool("document_create")["document"]

    def stop(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def send(self, commands: list[Command]) -> None:
        batch: list[Command] = []
        for command in commands:
            batch.append(command)
            if command.one_body:
                self._run(batch)
                self._check_one_body(command)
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

    def _check_one_body(self, command: Command) -> None:
        """Count the target and the pieces that the command made of it."""
        target = command.params["def"]["target"]
        piece = f"{command.params['uid']}."
        ids = [body["uid"] for body in self.query({"query": "bodies"})]
        count = sum(uid == target or uid.startswith(piece) for uid in ids)
        if count != 1:
            raise BackendError(NOT_ONE_BODY.format(count=count))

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
