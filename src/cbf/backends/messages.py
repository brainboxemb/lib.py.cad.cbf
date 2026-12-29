"""Pass on what a backend says to its CAD program, and what that answers.

---
api: [API-MESSAGE]
architecture: [ARCH-BACKEND-01]
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Message:
    """One command or question to a CAD program, with its answer.

    ---
    api: [API-MESSAGE]
    """

    name: str
    params: dict[str, Any]
    answer: Any
    error: str | None
    builds: bool


class ReadAlong:
    """Stands between a backend and its session, and passes every message on.

    A subclass adds the calls that its program has.
    """

    def __init__(self, session: Any, listener: Callable[[Message], None]) -> None:
        self._session = session
        self._listener = listener

    @classmethod
    def wrap(cls, session: Any, listener: Callable[[Message], None] | None) -> Any:
        """Return the session itself when nobody reads along."""
        return cls(session, listener) if listener else session

    def __getattr__(self, name: str) -> Any:
        """Leave everything else, such as closing, to the real session."""
        return getattr(self._session, name)

    def _ask(
        self, name: str, params: dict[str, Any], builds: bool, run: Callable[[], Any]
    ) -> Any:
        """Run a command and pass it on, also when it fails.

        ---
        rules: [MESSAGE-01]
        """
        try:
            answer = run()
        except Exception as error:
            self._listener(Message(name, params, None, str(error), builds))
            raise
        self._listener(Message(name, params, answer, None, builds))
        return answer
