"""Check CBF: everything, or only the part you ask for.

See docs/workflow.md for examples.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from tools import probes
from tools.examples import page as examples_page
from tools.examples import run as examples_run
from tools.trace import links, page

ROOT = Path(__file__).parent
LOGS = ROOT / "build" / "logs"
EXAMPLES = ROOT / "build" / "examples"
RESULTS = ROOT / "build" / "results"
PARTS = ("style", "unit", "rules", "trace")
NAMED = ("rule", "probe")
PROGRAMS = ("solidcraft", "mitcad")
MAX_LINES = 20


def main() -> int:
    arguments = _arguments()
    LOGS.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    programs = PROGRAMS if arguments.cad == "all" else (arguments.cad,)
    programs = [name for name in programs if name]
    match arguments.part:
        case "all":
            passed = [_run(part, programs) for part in PARTS]
        case "rule":
            passed = [rules(programs, arguments.name)]
        case "probe":
            passed = [probe(programs, arguments.name)]
        case "examples":
            passed = [examples(programs), examples_overview()]
        case "page":
            passed = [examples_overview()]
        case part:
            passed = [_run(part, programs)]
    return 0 if all(passed) else 1


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "part",
        nargs="?",
        default="all",
        choices=("all", *PARTS, *NAMED, "examples", "page"),
    )
    parser.add_argument("name", nargs="?", default="", help="for rule and probe")
    parser.add_argument("--cad", choices=("all", *PROGRAMS), help="measure in CAD")
    arguments = parser.parse_args()
    if arguments.part == "rule" and not arguments.name:
        parser.error("name the rule, for example: rule CUT-01")
    if arguments.part in ("probe", "examples") and not arguments.cad:
        parser.error(f"{arguments.part} needs a CAD program: add --cad")
    if arguments.name and arguments.part not in NAMED:
        parser.error(f"{arguments.part} takes no name")
    return arguments


def _run(part: str, programs: list[str]) -> bool:
    if part == "rules":
        return rules(programs)
    return {"style": style, "unit": unit, "trace": trace}[part]()


def style() -> bool:
    lint = _call("style", "ruff", "check", "--output-format=concise", ".")
    layout = _call("layout", "ruff", "format", "--check", ".")
    return _report("style", "", _problem_lines(lint) + _problem_lines(layout))


def unit() -> bool:
    result = _call("unit", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider")
    summary = (result.stdout.strip().splitlines() or [""])[-1]
    return _report("unit", summary, _problem_lines(result))


def rules(programs: list[str], rule: str = "") -> bool:
    name = "-".join(["rules", *filter(None, [rule]), *programs])
    # Results of a single rule stay out of the overview, which shows full runs.
    path = (LOGS if rule else RESULTS) / f"{name}.json"
    path.unlink(missing_ok=True)
    command = ["behave", "--no-color", "-D", f"results={path}"]
    if programs:
        command += ["-D", f"cad={','.join(programs)}"]
    if rule:
        command += [f"--tags=@{rule}"]
    result = _call(name, *command)
    if not path.exists():
        return _report(name, "", _problem_lines(result) or ["behave did not run"])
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
    measured = sum(item["cad"] for item in scenarios)
    where = f", {measured} measured in {' and '.join(programs)}" if programs else ""
    return _report(name, f"{len(scenarios)} scenarios{where}", problems)


def trace() -> bool:
    found = links.read(ROOT)
    path = ROOT / "build" / "trace.html"
    page.write(found, path)
    summary = f"{len(found.items)} ids, see {path.relative_to(ROOT).as_posix()}"
    return _report("trace", summary, found.problems)


def probe(programs: list[str], word: str) -> bool:
    count, problems = probes.run(ROOT, programs, word)
    if not count:
        problems = [f"no probe has {word!r} in its id for {' or '.join(programs)}"]
    return _report("probe", f"{count} probes as noted", problems)


def examples(programs: list[str]) -> bool:
    count, problems = examples_run.run(ROOT, EXAMPLES, programs)
    return _report("examples", f"{count} built in {' and '.join(programs)}", problems)


def examples_overview() -> bool:
    found = examples_page.read(ROOT, EXAMPLES)
    path = ROOT / "build" / "examples.html"
    path.write_text(examples_page.html(found), encoding="utf-8")
    path.with_suffix(".md").write_text(examples_page.summary(found), encoding="utf-8")
    problems = [f"{item.name}: {text}" for item in found for text in item.problems]
    summary = f"{len(found)} examples, see {path.relative_to(ROOT).as_posix()}"
    return _report("page", summary, problems)


def _call(log: str, module: str, *arguments: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, "-m", module, *arguments],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    (LOGS / f"{log}.log").write_text(result.stdout, encoding="utf-8")
    return result


def _problem_lines(result: subprocess.CompletedProcess[str]) -> list[str]:
    return result.stdout.strip().splitlines() if result.returncode else []


def _report(name: str, summary: str, problems: list[str]) -> bool:
    if not problems:
        print(f"{name}: ok" + (f" ({summary})" if summary else ""))
        return True
    print(f"{name}: FAILED")
    lines = "\n".join(problems).splitlines()
    print("\n".join(f"  {line}" for line in lines[:MAX_LINES]))
    if len(lines) > MAX_LINES:
        print(f"  ... {len(lines) - MAX_LINES} more lines; see build/logs")
    return False


if __name__ == "__main__":
    sys.exit(main())
