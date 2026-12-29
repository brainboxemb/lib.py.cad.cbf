"""One open design in MitCAD: ask it something, or change it.

---
architecture: [ARCH-BACKEND-01]
"""

from typing import Any

from cbf.backends.base import Command
from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError


class Design:
    """An empty design at first."""

    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self.document = connection.tool("document_create")["document"]

    def tool(self, name: str, **arguments: Any) -> dict[str, Any]:
        """Call a MitCAD tool for this design."""
        return self._connection.tool(name, document=self.document, **arguments)

    def query(self, name: str, **arguments: Any) -> Any:
        """Ask something, such as which bodies there are."""
        return self.tool("model_query", query={"query": name, **arguments})["result"]

    def bodies(self) -> list[str]:
        """Return the id of every body."""
        return [body["uid"] for body in self.query("bodies")]

    def run(self, command: Command) -> dict[str, Any]:
        """Run one command and return what it made."""
        try:
            answer = self.tool(
                "model_command",
                command=[{"cmd": command.name, **command.params}],
                timeline="none",
                hints=False,
            )
        except BackendError as error:
            raise BackendError(f"{command.place}{error}") from error
        if not answer.get("applied") or answer.get("failed_features"):
            problem = answer.get("error") or answer.get("failed_features")
            raise BackendError(f"{command.place}MitCAD refused the model: {problem}")
        return answer["result"]
