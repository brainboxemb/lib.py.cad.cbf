"""Check the library, the runner or the tools: everything, or the part you ask for.

See tools/README.md for examples.

---
architecture: [ARCH-CHECK-01]
"""

import argparse
import json
import subprocess
import sys
from collections.abc import Sequence

from tools import probes
from tools.areas import BUILD, LIBRARY, ROOT, RUNNER, TEST_KINDS, TOOLS, Area
from tools.gallery import page as examples_page
from tools.gallery import run as examples_run
from tools.gallery.read import read as read_examples
from tools.trace import links
from tools.trace import page as trace_page

AREAS = {area.name: area for area in (LIBRARY, RUNNER, TOOLS)}
# The references come last, because their overview shows the other results.
PARTS = ("style", *TEST_KINDS, "rules", "measure", "trace")
NAMED = ("rule", "probe", "examples")
CAD_ONLY = ("measure", "probe", "examples")
PROGRAMS = ("solidcraft", "mitcad")
MAX_LINES = 20


def main(arguments: list[str] | None = None) -> int:
    options = _options(arguments)
    programs = list(PROGRAMS) if options.cad == "all" else [options.cad]
    programs = [name for name in programs if name]
    names = list(AREAS) if options.area == "all" else [options.area]
    passed = []
    for area in map(AREAS.get, names):
        area.results.mkdir(parents=True, exist_ok=True)
        area_programs = programs if area.name == LIBRARY.name else []
        parts = [options.part]
        if options.part in ("all", *PARTS):
            known = (*area.parts, "measure") if area_programs else area.parts
            wanted = PARTS if options.part == "all" else parts
            parts = [part for part in wanted if part in known]
        passed += [_run(area, part, options.name, area_programs) for part in parts]
    return 0 if all(passed) else 1


def _options(arguments: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python check.py", description=__doc__)
    parser.add_argument("area", nargs="?", default="all", choices=("all", *AREAS))
    parser.add_argument(
        "part", nargs="?", default="all", choices=("all", *PARTS, *NAMED)
    )
    parser.add_argument("name", nargs="?", default="", help="for " + ", ".join(NAMED))
    parser.add_argument("--cad", choices=("all", *PROGRAMS), help="measure in CAD")
    options = parser.parse_args(arguments)
    if options.part in (*NAMED, "measure") and options.area == "all":
        parser.error(f"choose a side, for example: library {options.part}")
    if options.part == "rule" and not options.name:
        parser.error("name the rule, for example: library rule CUT-01")
    if options.name and options.part not in NAMED:
        parser.error(f"{options.part} takes no name")
    if options.area in (RUNNER.name, TOOLS.name):
        if options.cad or options.part in CAD_ONLY:
            parser.error("only the library needs a CAD program; use: library")
        needed = "rules" if options.part == "rule" else options.part
        if needed not in ("all", *AREAS[options.area].parts):
            parser.error(f"{options.area} has no {needed}")
    if options.part in CAD_ONLY and not options.cad:
        parser.error(f"{options.part} needs a CAD program: add --cad")
    return options


def _run(area: Area, part: str, name: str, programs: list[str]) -> bool:
    match part:
        case "style":
            return style(area)
        case "trace":
            return trace(area)
        case "probe":
            return probe(programs, name)
        case "examples":
            return examples(programs, name)
        case "rules":
            return rules(area)
        case "rule" | "measure":
            return rules(area, programs, name)
        case _:
            return tests(area, part)


def style(area: Area) -> bool:
    lint = _call(area, "lint", "ruff", "check", "--output-format=concise", *area.style)
    layout = _call(area, "layout", "ruff", "format", "--check", *area.style)
    return _report(area, "style", "", _problem_lines(lint) + _problem_lines(layout))


def tests(area: Area, kind: str) -> bool:
    options = ("-q", "--tb=line", "-p", "no:cacheprovider")
    result = _call(area, kind, "pytest", *options, str(area.tests / kind))
    summary = (result.stdout.strip().splitlines() or [""])[-1]
    return _report(area, kind, summary, _problem_lines(result))


def rules(area: Area, programs: Sequence[str] = (), rule: str = "") -> bool:
    """Run the scenarios without CAD, or only the measurements in some programs.

    For a single rule, run both.
    """
    name = "-".join([rule or ("measure" if programs else "rules"), *programs])
    # Results of a single rule stay out of the overview, which shows full runs.
    path = (area.build if rule else area.results) / f"{name}.json"
    path.unlink(missing_ok=True)
    command = ["--no-color", "-f", "tools.scenario_results:Results", "-o", str(path)]
    if programs:
        command += ["-D", f"cad={','.join(programs)}"]
    if rule:
        command += [f"--tags=@{rule}"]
    if not programs:
        command += ["--tags=not @cad"]
    elif not rule:
        command += ["--tags=@cad"]
    result = _call(area, name, "behave", *command, str(area.features))
    if not path.exists():
        lines = _problem_lines(result) or ["behave did not run"]
        return _report(area, name, "", lines)
    scenarios = json.loads(path.read_text("utf-8"))
    problems = [
        f"{item['place']} {item['scenario']}\n  {item['step']}\n  {item['problem']}"
        for item in scenarios
        if not item["passed"]
    ]
    if not scenarios:
        problems = [f"no scenario ran for {rule or 'any rule'}"]
    elif result.returncode and not problems:
        problems = _problem_lines(result)
    return _report(area, name, f"{len(scenarios)} scenarios", problems)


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
    lines = "\n".join(problems).splitlines()
    print("\n".join(f"  {line}" for line in lines[:MAX_LINES]))
    if len(lines) > MAX_LINES:
        hidden = len(lines) - MAX_LINES
        print(f"  ... {hidden} more lines; see build/{area.name}/logs")
    return False
