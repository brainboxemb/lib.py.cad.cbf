"""Read what to check, and refuse a request that makes no sense.

---
architecture: [ARCH-CHECK-01]
"""

import argparse

from tools.areas import AREAS, LIBRARY, TEST_KINDS

# The references come last, because their overview shows the other results.
PARTS = ("style", "complexity", *TEST_KINDS, "rules", "measure", "trace")
NAMED = ("rule", "probe", "examples")
BY_REQUEST = (*NAMED, "open")
"""What never runs by itself, also not when everything is checked."""
CAD_ONLY = ("measure", "probe", "examples", "open")
PROGRAMS = ("solidcraft", "mitcad")


def read(arguments: list[str] | None, description: str) -> argparse.Namespace:
    """Return area, part, name and programs."""
    parser = argparse.ArgumentParser(prog="python check.py", description=description)
    parser.add_argument("area", nargs="?", default="all", choices=("all", *AREAS))
    parser.add_argument(
        "part", nargs="?", default="all", choices=("all", *PARTS, *BY_REQUEST)
    )
    parser.add_argument("name", nargs="?", default="", help="for " + ", ".join(NAMED))
    parser.add_argument("--cad", choices=("all", *PROGRAMS), help="measure in CAD")
    parser.add_argument(
        "--new", action="store_true", help="measure only what differs from last time"
    )
    options = parser.parse_args(arguments)
    if problem := _wrong_name(options) or _wrong_side(options) or _wrong_cad(options):
        parser.error(problem)
    options.programs = list(PROGRAMS) if options.cad == "all" else [options.cad]
    options.programs = [name for name in options.programs if name]
    return options


def _wrong_name(options: argparse.Namespace) -> str:
    if options.part == "rule" and not options.name:
        return "name the rule, for example: library rule CUT-01"
    if options.name and options.part not in NAMED:
        return f"{options.part} takes no name"
    return ""


def _wrong_side(options: argparse.Namespace) -> str:
    if options.area == "all":
        needs_side = options.part in (*BY_REQUEST, "measure")
        example = f"library {options.part}"
        return f"choose a side, for example: {example}" if needs_side else ""
    needed = "rules" if options.part == "rule" else options.part
    if needed in ("all", *CAD_ONLY, *AREAS[options.area].parts):
        return ""
    return f"{options.area} has no {needed}"


def _wrong_cad(options: argparse.Namespace) -> str:
    needs_cad = options.part in CAD_ONLY
    if options.area not in ("all", LIBRARY.name) and (options.cad or needs_cad):
        return "only the library needs a CAD program; use: library"
    if options.new and options.part != "measure":
        return "--new is only for measure"
    if needs_cad and not options.cad:
        return f"{options.part} needs a CAD program: add --cad"
    return ""
