"""One open design in MitCAD: find it, ask it something, or change it.

---
architecture: [ARCH-BACKEND-01]
"""

from typing import Any, Literal, Self

from cbf.backends.base import NOT_NEW, Command
from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError

_AT_ONCE = 1000
"""How many faces or edges we ask for in one question."""


class Design:
    """An empty design at first.

    The connection is ours, or the session of a caller. Only its `tool` is used.
    """

    def __init__(self, connection: Any, document: str) -> None:
        self._connection = connection
        self.document = document

    @classmethod
    def create(cls, connection: Connection) -> Self:
        """Start a new design in a MitCAD of our own."""
        return cls(connection, connection.tool("document_create")["document"])

    @classmethod
    def find_new(cls, session: Any) -> Self:
        """Take the active design of the caller, and refuse it when it holds work.

        We remember which one it is, so the user can look at another design while we
        build. MitCAD without a window does not say which design is active.

        ---
        rules: [OPEN-01]
        probes: [PROBE-OPEN-02]
        """
        designs = session.tool("document_list")["documents"]
        active = [one for one in designs if one.get("active", len(designs) == 1)]
        if not active:
            raise BackendError("There is no open design; open a new one first.")
        state = active[0]["state"]
        if active[0]["path"] or state["modified"] or state["redo"]:
            name = active[0].get("name") or active[0]["document"]
            raise BackendError(NOT_NEW.format(name))
        return cls(session, active[0]["document"])

    def tool(self, name: str, **arguments: Any) -> dict[str, Any]:
        """Call a MitCAD tool for this design."""
        return self._connection.tool(name, document=self.document, **arguments)

    def query(self, name: str, **arguments: Any) -> Any:
        """Ask something, such as which bodies there are."""
        return self.tool("model_query", query={"query": name, **arguments})["result"]

    def all_of(
        self, kind: Literal["faces", "edges"], body: str, **arguments: Any
    ) -> list[dict[str, Any]]:
        """Return all faces or all edges of a body.

        From 0.100.0 MitCAD gives only the first 40, unless you ask for a part. So we
        ask for one part after another, until we have them all.

        ---
        probes: [PROBE-EDGE-05]
        """
        rows: list[dict[str, Any]] = []
        while True:
            asked = {"body": body, "offset": len(rows), "limit": _AT_ONCE}
            part = self.query(kind, **asked, **arguments)
            total, is_next = part["total"], part["offset"] == len(rows)
            rows += part[kind]
            if is_next and len(rows) == total:
                return rows
            if not is_next or not part[kind] or len(rows) > total:
                raise BackendError(
                    f"MitCAD gave {len(rows)} of the {total} {kind} of {body}."
                )

    def bodies(self) -> list[str]:
        """Return the id of every body."""
        return [body["uid"] for body in self.query("bodies")]

    def box(self, body: str) -> tuple[list[float], list[float]]:
        """Return the lowest and the highest coordinates of a body."""
        bodies = self.query("bodies", properties=True)
        box = next(one["bbox"] for one in bodies if one["uid"] == body)
        return box["min"], box["max"]

    def run(self, command: Command) -> dict[str, Any]:
        """Run one command and return what it made."""
        try:
            answer = self.tool(
                "model_command",
                command=[{"cmd": command.name, **command.params}],
                timeline="none",
                hints=False,
            )
        except Exception as error:  # A session of the caller has its own errors.
            raise BackendError(f"{command.place}{error}") from error
        if not answer.get("applied") or answer.get("failed_features"):
            problem = answer.get("error") or answer.get("failed_features")
            raise BackendError(f"{command.place}MitCAD refused the model: {problem}")
        return answer["result"]
