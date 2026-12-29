"""Check the library, the runner or the tools: everything, or the part you ask for.

See tools/README.md for examples.

---
architecture: [ARCH-CHECK-01]
complexity: medium
reason: A list of separate checks, each easy to follow.
"""

import json
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from tools import complexity, options, probes
from tools.areas import AREAS, BUILD, LIBRARY, ROOT, Area
from tools.gallery import page as examples_page
from tools.gallery import run as examples_run
from tools.gallery.read import read as read_examples
from tools.trace import links
from tools.trace import page as trace_page

MAX_LINES = 20


def main(arguments: list[str] | None = None) -> int:
    asked = options.read(arguments, __doc__.split("\n---")[0])
    names = list(AREAS) if asked.area == "all" else [asked.area]
    passed = []
    for area in map(AREAS.get, names):
        area.results.mkdir(parents=True, exist_ok=True)
        programs = asked.programs if area.name == LIBRARY.name else []
        for part in _parts(area, asked.part, programs):
            passed.append(_run(area, part, asked.name, programs))
    return 0 if all(passed) else 1


def _parts(area: Area, part: str, programs: list[str]) -> list[str]:
    """Return what to run; when everything is checked, leave out what is not there."""
    if part in options.BY_REQUEST:
        return [part]
    known = (*area.parts, "measure") if programs else area.parts
    wanted = options.PARTS if part == "all" else (part,)
    return [name for name in wanted if name in known]


def _run(area: Area, part: str, name: str, programs: list[str]) -> bool:
    if part in options.TEST_KINDS:
        return tests(area, part)
    runs = {
        "style": lambda: style(area),
        "complexity": lambda: sizes(area),
        "rules": lambda: rules(area, "rules"),
        "rule": lambda: rules(area, "rule", programs, name),
        "measure": lambda: rules(area, "measure", programs),
        "open": lambda: rules(area, "open", programs),
        "trace": lambda: trace(area),
        "probe": lambda: probe(programs, name),
        "examples": lambda: examples(programs, name),
    }
    return runs[part]()


def style(area: Area) -> bool:
    lint = _call(area, "lint", "ruff", "check", "--output-format=concise", *area.python)
    layout = _call(area, "layout", "ruff", "format", "--check", *area.python)
    return _report(area, "style", "", _problem_lines(lint) + _problem_lines(layout))


def sizes(area: Area) -> bool:
    """Warn about large files and functions; a warning does not fail the check."""
    warnings = complexity.find(area)
    summary = f"{len(warnings)} warnings" if warnings else ""
    _report(area, "complexity", summary, [])
    _show(area, warnings)
    return True


def tests(area: Area, kind: str) -> bool:
    options = ("-q", "--tb=line", "-p", "no:cacheprovider")
    result = _call(area, kind, "pytest", *options, str(area.tests / kind))
    summary = (result.stdout.strip().splitlines() or [""])[-1]
    return _report(area, kind, summary, _problem_lines(result))


def rules(area: Area, part: str, programs: Sequence[str] = (), rule: str = "") -> bool:
    """Run the scenarios without CAD, the measurements, or those for an open program.

    For a single rule, run the first two.
    """
    name = "-".join([rule or part, *programs])
    # Results of a single rule or an open program stay out of the overview, which shows
    # full runs.
    path = (area.results if part in options.PARTS else area.build) / f"{name}.json"
    path.unlink(missing_ok=True)
    command = ["--no-color", "-f", "tools.scenario_results:Results", "-o", str(path)]
    if programs:
        command += ["-D", f"cad={','.join(programs)}"]
    command += _tags(part, rule, bool(programs))
    result = _call(area, name, "behave", *command, str(area.features))
    if not path.exists():
        lines = _problem_lines(result) or ["behave did not run"]
        return _report(area, name, "", lines)
    count, problems = _failures(path)
    if not count:
        problems = [f"no scenario ran for {rule or 'any rule'}"]
    problems = problems or _problem_lines(result)
    return _report(area, name, f"{count} scenarios", problems)


def _tags(part: str, rule: str, measures: bool) -> list[str]:
    """Choose the scenarios; one rule runs all that needs no open program."""
    if part in ("open", "measure"):
        return ["--tags=@open" if part == "open" else "--tags=@cad"]
    chosen = [f"--tags=@{rule}"] if rule else []
    without = ("open",) if measures else ("open", "cad")
    return [*chosen, *(f"--tags=not @{tag}" for tag in without)]


def _failures(path: Path) -> tuple[int, list[str]]:
    """Return how many scenarios ran, and what went wrong."""
    scenarios = json.loads(path.read_text("utf-8"))
    problems = [
        f"{item['place']} {item['scenario']}\n  {item['step']}\n  {item['problem']}"
        for item in scenarios
        if not item["passed"]
    ]
    return len(scenarios), problems


def trace(area: Area) -> bool:
    found = links.read(area)
    path = area.build / "trace.html"
    trace_page.write(found, path)
    summary = f"{len(found.items)} ids, see {path.relative_to(ROOT).as_posix()}"
    return _report(area, "trace", summary, found.problems)


def probe(programs: list[str], word: str) -> bool:
    count, problems = probes.run(LIBRARY, programs, word)
    if not count:
        problems = [f"no probe has {word!r} in its id for {' or '.join(programs)}"]
    return _report(LIBRARY, "probe", f"{count} probes as noted", problems)


def examples(programs: list[str], word: str) -> bool:
    output = BUILD / "examples"
    count = examples_run.run(LIBRARY, output, programs, word)
    built = [item for item in read_examples(LIBRARY, output) if item.results]
    path = output / "index.html"
    path.write_text(examples_page.html(built), encoding="utf-8")
    problems = [f"{item.name}: {text}" for item in built for text in item.problems]
    if not count:
        problems = [f"no example has {word!r} in its name"]
    summary = f"{count} built, see {path.relative_to(ROOT).as_posix()}"
    return _report(LIBRARY, "examples", summary, problems)


def _call(
    area: Area, log: str, module: str, *arguments: str
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, "-m", module, *arguments],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    folder = area.build / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{log}.log").write_text(result.stdout, encoding="utf-8")
    return result


def _problem_lines(result: subprocess.CompletedProcess[str]) -> list[str]:
    return result.stdout.strip().splitlines() if result.returncode else []


def _report(area: Area, part: str, summary: str, problems: list[str]) -> bool:
    name = f"{area.name} {part}"
    if not problems:
        print(f"{name}: ok" + (f" ({summary})" if summary else ""))
        return True
    print(f"{name}: FAILED")
    _show(area, problems)
    return False


def _show(area: Area, problems: list[str]) -> None:
    lines = "\n".join(problems).splitlines()
    for line in lines[:MAX_LINES]:
        print(f"  {line}")
    if len(lines) > MAX_LINES:
        hidden = len(lines) - MAX_LINES
        print(f"  ... {hidden} more lines; see build/{area.name}/logs")
