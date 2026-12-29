"""Stands between CBF and a MitCAD session, and passes every message on.

---
rules: [MESSAGE-01]
architecture: [ARCH-BACKEND-01]
"""

from typing import Any

from cbf.backends import messages

_BUILDS = {"model_command", "document_create", "document_close"}


class ReadAlong(messages.ReadAlong):
    """A session that works like the real one."""

    def tool(self, name: str, **arguments: Any) -> Any:
        run = self._session.tool
        command, params = _open_envelope(name, arguments)
        return self._ask(
            command,
            params,
            name in _BUILDS,
            lambda: run(name, **arguments),
        )

    def picture(self, name: str, **arguments: Any) -> Any:
        run = self._session.picture
        return self._ask(name, arguments, False, lambda: run(name, **arguments))


def _open_envelope(name: str, arguments: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Return the command or the question itself; CBF sends one at a time."""
    match name, arguments:
        case "model_command", {"command": [{"cmd": command, **params}]}:
            return command, params
        case "model_query", {"query": {"query": question, **params}}:
            return question, params
    return name, arguments
