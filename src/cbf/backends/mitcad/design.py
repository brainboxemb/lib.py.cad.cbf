"""One open design in MitCAD: find it, ask it something, or change it.

---
architecture: [ARCH-BACKEND-01]
"""

from typing import Any, Self

from cbf.backends.base import NOT_NEW, Command
from cbf.backends.mitcad.connection import Connection
from cbf.errors import BackendError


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

    def edge_rows(self, body: str) -> list[dict[str, Any]]:
        """Read the whole edge inventory, including geometric data for each edge.

        MitCAD 0.100 can return a page instead of a list for a large body.
        Read subsequent pages before any edge is selected or the design changes.
        """
        answer = self.query("edges", body=body, geometry=True)
        if isinstance(answer, list):
            if not all(isinstance(row, dict) for row in answer):
                raise BackendError("MitCAD returned invalid edge rows.")
            return answer

        total = answer.get("total") if isinstance(answer, dict) else None
        if type(total) is not int or total < 0:
            raise BackendError("MitCAD returned an invalid edge inventory.")
        rows: list[dict[str, Any]] = []
        indices: set[int] = set()
        while True:
            if (
                not isinstance(answer, dict)
                or type(answer.get("offset")) is not int
                or answer["offset"] != len(rows)
                or type(answer.get("total")) is not int
                or answer["total"] != total
                or not isinstance(answer.get("edges"), list)
            ):
                raise BackendError("MitCAD returned an inconsistent edge page.")
            page = answer["edges"]
            if len(rows) + len(page) > total or not page and len(rows) < total:
                raise BackendError("MitCAD returned an incomplete edge page.")
            for row in page:
                index = row.get("index") if isinstance(row, dict) else None
                if type(index) is not int or not 0 <= index < total or index in indices:
                    raise BackendError(
                        "MitCAD returned a missing or repeated edge index."
                    )
                indices.add(index)
                rows.append(row)
            if len(rows) == total:
                return rows
            answer = self.query(
                "edges", body=body, geometry=True, offset=len(rows), limit=40
            )
            # A complete final list can also be validated by its index inventory.
            if isinstance(answer, list):
                answer = {"edges": answer, "offset": len(rows), "total": total}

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
