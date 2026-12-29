"""Run mitcad-cli and exchange messages with it.

MitCAD has no Python library. It offers the MCP protocol: one JSON message per
line over standard input and output.

---
architecture: [ARCH-BACKEND-01]
"""

import base64
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from cbf.errors import BackendError


class Connection:
    """One running mitcad-cli process.

    It has designs of its own. With `--connect` it passes everything on to the MitCAD
    window that is open, and closing it leaves that window as it is.
    """

    def __init__(self, program: str, *mode: str) -> None:
        self._workspace = tempfile.TemporaryDirectory(prefix="cbf-mitcad-")
        self._log = tempfile.TemporaryFile("w+")  # noqa: SIM115
        self._id = 0
        try:
            self._process = subprocess.Popen(
                [program, "mcp", *(mode or ("--workspace", self._workspace.name))],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=self._log,
                text=True,
            )
        except OSError as error:
            self._clean_up()
            raise BackendError(f"Cannot start {program}: {error}") from error
        try:
            self._request(
                "initialize",
                {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "cbf", "version": "0"},
                },
            )
            self._write({"method": "notifications/initialized", "params": {}})
        except BackendError:
            self.close()
            raise

    @property
    def workspace(self) -> Path:
        """The only folder where MitCAD may write files."""
        return Path(self._workspace.name)

    def tool(self, name: str, **arguments: Any) -> dict[str, Any]:
        """Call one MitCAD tool and return its answer."""
        return self._call(name, arguments)[0]

    def picture(self, name: str, **arguments: Any) -> bytes:
        """Call a MitCAD tool that draws, and return its picture."""
        blocks = self._call(name, arguments)[1]
        data = next(block["data"] for block in blocks if block["type"] == "image")
        return base64.b64decode(data)

    def _call(self, name: str, arguments: dict[str, Any]) -> tuple[Any, list[Any]]:
        answer = self._request("tools/call", {"name": name, "arguments": arguments})
        content = answer.get("structuredContent")
        if content is None:
            content = json.loads(answer["content"][0]["text"])
        if answer.get("isError"):
            raise BackendError(f"MitCAD {name}: {content.get('error', content)}")
        return content, answer.get("content", [])

    def close(self) -> None:
        """Stop the process and remove its temporary files."""
        self._process.terminate()
        try:
            self._process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait()
        self._process.stdin.close()
        self._process.stdout.close()
        self._clean_up()

    def _clean_up(self) -> None:
        self._log.close()
        self._workspace.cleanup()

    def _write(self, message: dict[str, Any]) -> None:
        try:
            self._process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
            self._process.stdin.flush()
        except OSError as error:
            raise BackendError(f"MitCAD stopped: {self._last_log()}") from error

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        self._id += 1
        self._write({"id": self._id, "method": method, "params": params})
        for line in self._process.stdout:
            message = json.loads(line)
            if message.get("id") != self._id:
                continue
            if "error" in message:
                raise BackendError(f"MitCAD {method}: {message['error']}")
            return message["result"]
        raise BackendError(f"MitCAD stopped: {self._last_log()}")

    def _last_log(self) -> str:
        self._log.seek(0)
        return self._log.read()[-500:].strip() or "no message"
