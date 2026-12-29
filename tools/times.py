"""Keep how long every check took, and make a report of it.

`python -m tools.times library` shows the report of the last check. On GitHub it also
has the steps of the job, and stands on the page of the run.

---
architecture: [ARCH-TIME-01]
"""

import json
import os
import sys
import urllib.request
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import Any

from tools.areas import AREAS, Area

SLOWEST = 10
WORTH_SHOWING = 0.1
"""Faster models, in seconds, only make the report longer."""
_PARTS = "parts.json"


def folder(area: Area) -> Path:
    return area.build / "times"


def write_parts(area: Area, seconds: dict[str, float]) -> None:
    path = folder(area) / _PARTS
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(seconds, indent=1), encoding="utf-8")


def forget_models(area: Area) -> None:
    for path in _models(area):
        path.unlink()


def built(area: Area) -> str:
    """Say in a few words how many models were built."""
    models = [model for path in _models(area) for model in _read(path)]
    new = sum(not model["remembered"] for model in models)
    return f", {new} of {len(models)} models built" if models else ""


def report(area: Area, steps: Iterable[tuple[str, float]] = ()) -> str:
    """Return the times as Markdown."""
    parts = folder(area) / _PARTS
    lines = [f"## Times: {area.name}"]
    lines += _table("Step on GitHub", steps)
    lines += _table("Check", _read(parts).items() if parts.is_file() else ())
    for path in _models(area):
        lines += _of_models(path.stem, _read(path))
    return "\n".join(lines) + "\n"


def _of_models(program: str, models: list[dict[str, Any]]) -> list[str]:
    new = [model for model in models if not model["remembered"]]
    seconds = sum(model["seconds"] for model in new)
    lines = [
        "",
        f"**{program}**: {len(new)} models built, {len(models) - len(new)} the same as "
        f"before. Building took {seconds:.1f} s, spread over the sessions.",
    ]
    slowest = sorted(new, key=lambda model: -model["seconds"])[:SLOWEST]
    rows = [(model["place"], model["seconds"]) for model in slowest]
    rows = [row for row in rows if row[1] >= WORTH_SHOWING]
    return lines + _table("Slowest models", rows)


def _table(title: str, rows: Iterable[tuple[str, float]]) -> list[str]:
    lines = [f"| {name.replace('|', '/')} | {spent:.1f} |" for name, spent in rows]
    return ["", f"| {title} | Seconds |", "| --- | ---: |", *lines] if lines else []


def steps_of(jobs: list[dict[str, Any]], runner: str) -> list[tuple[str, float]]:
    """Return the finished steps of the job that this runner is working on."""
    return [
        (step["name"], _seconds(step))
        for job in jobs
        if job["runner_name"] == runner and job["status"] == "in_progress"
        for step in job["steps"]
        if step["completed_at"]
    ]


def _seconds(step: dict[str, Any]) -> float:
    started, ready = (
        datetime.fromisoformat(step[name]) for name in ("started_at", "completed_at")
    )
    return (ready - started).total_seconds()


def _steps_on_github() -> list[tuple[str, float]]:
    """Ask GitHub about this run; without an answer the report has no steps."""
    if not {"GH_TOKEN", "GITHUB_RUN_ID"} <= set(os.environ):
        return []
    run = "{GITHUB_API_URL}/repos/{GITHUB_REPOSITORY}/actions/runs/{GITHUB_RUN_ID}"
    request = urllib.request.Request(
        run.format_map(os.environ) + "/jobs?per_page=100",
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return steps_of(json.load(answer)["jobs"], os.environ["RUNNER_NAME"])
    except OSError as error:
        print(f"GitHub did not tell the times of the steps: {error}", file=sys.stderr)
        return []


def _models(area: Area) -> list[Path]:
    return sorted(set(folder(area).glob("*.json")) - {folder(area) / _PARTS})


def _read(path: Path) -> Any:
    return json.loads(path.read_text("utf-8"))


def main() -> None:
    text = report(AREAS[sys.argv[1]], _steps_on_github())
    print(text)
    if page := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(page).open("a", encoding="utf-8") as file:
            file.write(text)


if __name__ == "__main__":
    main()
