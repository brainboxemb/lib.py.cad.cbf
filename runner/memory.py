"""Remember what a CAD program answered, and check a model against that later.

We keep every message that CBF sent for a model, with its answer. Later CBF builds the
same model again, and gets the answers from this memory instead of from the program. As
long as CBF sends exactly the same messages, the program would make the same solid. At
the first other message the model is new, and must really be built.

---
architecture: [ARCH-MEMORY-01]
"""

import hashlib
import json
from pathlib import Path
from typing import Any

from cbf.backends import Backend

Calls = list[list[Any]]
"""Messages in order; each has the name of the method, its arguments and the answer."""

START = "start"
"""Under this key we keep what the program answered when it started."""
_DIFFERS = "document"
"""The number of a design depends on how many were made before, so it says nothing."""


class OtherMessage(BaseException):
    """CBF sends something else than before.

    No Exception, because a backend turns every Exception of a session into a refusal.
    """


class Recorder:
    """Stands before the session of a CAD program and keeps what passes."""

    def __init__(self, session: Any) -> None:
        self._session = session
        self._calls: Calls | None = []

    def take(self) -> Calls | None:
        """Return the messages since the last time, or nothing if we cannot use them."""
        calls, self._calls = self._calls, []
        return calls

    def __getattr__(self, name: str) -> Any:
        found = getattr(self._session, name)
        if not callable(found):
            return found

        def call(*arguments: Any, **named: Any) -> Any:
            message = _message(name, arguments, named)
            try:
                answer = found(*arguments, **named)
            except Exception:
                self._calls = None  # A refusal is always asked again.
                raise
            try:
                if self._calls is not None:
                    self._calls.append([*message, json.loads(json.dumps(answer))])
            except TypeError:  # Such as a picture.
                self._calls = None
            return answer

        return call


class Player:
    """Stands in for the session, and answers from memory."""

    def __init__(self, calls: Calls) -> None:
        self.play(calls)

    def play(self, calls: Calls) -> None:
        self._left = iter(calls)

    @property
    def is_done(self) -> bool:
        """Whether CBF sent everything that it sent before."""
        return next(self._left, None) is None

    def close(self) -> None:
        """There is nothing to close."""

    def __getattr__(self, name: str) -> Any:
        def call(*arguments: Any, **named: Any) -> Any:
            *known, answer = next(self._left, (None, None, None))
            if known != _message(name, arguments, named):
                raise OtherMessage(name)
            return answer

        return call


class Memory:
    """What one CAD program answered for every model, in a file.

    A file is only right for one version of the program.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._calls: dict[str, Calls] = {}
        if path.is_file():
            self._calls = json.loads(path.read_text("utf-8"))

    def find(self, key: str) -> Calls | None:
        return self._calls.get(key)

    def add(self, found: dict[str, Calls]) -> None:
        self._calls |= found

    def forget(self) -> None:
        self._calls = {}

    def save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(self._calls), encoding="utf-8")


def key_of(backend: Backend, model: Any) -> str:
    """Return the same text for models that give the same commands."""
    commands = [
        [command.name, command.params, repr(command.finish and command.finish.edges)]
        for command in backend.translate(model)
    ]
    return hashlib.sha256(json.dumps(commands, default=repr).encode()).hexdigest()


def with_session(program: type[Backend], change: Any) -> type[Backend]:
    """Return the same backend, which gets its session from change.

    That gets the method that starts the real program, and returns the session to use.
    """

    class Changed(program):
        def _connect(self) -> Any:
            self.heard = change(super()._connect)
            return self.heard

    Changed.__name__ = program.__name__
    return Changed


def _message(name: str, arguments: tuple[Any, ...], named: dict[str, Any]) -> list[Any]:
    kept = {key: value for key, value in named.items() if key != _DIFFERS}
    return [name, json.loads(json.dumps([arguments, kept], default=repr))]
