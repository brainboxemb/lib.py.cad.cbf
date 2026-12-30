"""Stands between CBF and a SolidCraft session, and passes every message on.

---
rules: [MESSAGE-01]
architecture: [ARCH-BACKEND-01]
"""

from typing import Any

from cbf.backends import messages

_QUESTIONS = ("inspect.", "select.", "selection.", "file.save", "file.export")
_QUESTIONS += ("material.list", "component.properties")
"""These commands leave the design as it is, and so do those that end in .inspect."""


class ReadAlong(messages.ReadAlong):
    """A session that works like the real one."""

    def call_command(self, id: str, params: dict[str, Any]) -> Any:
        builds = not (id.startswith(_QUESTIONS) or id.endswith(".inspect"))
        run = self._session.call_command
        return self._ask(id, params, builds, lambda: run(id=id, params=params))

    def body_topology(self, **params: Any) -> Any:
        return self._question("body_topology", params)

    def measure(self, **params: Any) -> Any:
        return self._question("measure", params)

    def screenshot(self, **params: Any) -> Any:
        return self._question("screenshot", params)

    def _question(self, name: str, params: dict[str, Any]) -> Any:
        run = getattr(self._session, name)
        return self._ask(name, params, False, lambda: run(**params))
