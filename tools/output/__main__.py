"""Make, write or publish the output of the examples. See tools/README.md.

---
architecture: [ARCH-OUT-01]
"""

import argparse
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from tools.areas import BUILD, LIBRARY, ROOT
from tools.output import tasks
from tools.output.branches import Branches, GitBranches

OUTPUT = BUILD / "output"


def main(arguments: list[str] | None = None, branches: Branches | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.output", description=__doc__.split("\n---")[0]
    )
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make", help="make the output from build/examples")
    make.add_argument(
        "--checkout", type=Path, default=ROOT, help="folder with the examples to show"
    )
    make.add_argument("--run", default="", help="address of the GitHub run")
    make.add_argument("--source", default="", help="address of the source files")
    write = commands.add_parser("write", help="write build/output to its branch")
    for command in (make, write):
        command.add_argument("target", help="a pull request number, or main")
    commands.add_parser("publish", help="put all output branches on gh-pages")
    options = parser.parse_args(arguments)
    branches = branches or GitBranches(ROOT)
    try:
        if options.command == "publish":
            print(f"published: {', '.join(tasks.publish(branches))}")
            return 0
        name = tasks.target(options.target)
        if options.command == "write":
            files = tasks.read_folder(OUTPUT)
            print(f"written: {tasks.write(branches, name, files)}")
            return 0
        from tools.gallery.read import read  # Needs PyYAML; write and publish do not.

        root = options.checkout.resolve()
        if root != ROOT:
            tasks.refuse_links(root)
        area = replace(LIBRARY, root=root, base=root)
        examples = read(area, root / "build" / "examples")
        files = tasks.make(examples, name, _commit(root), options.run, options.source)
        tasks.write_folder(OUTPUT, files)
        print(f"made: {OUTPUT.relative_to(ROOT).as_posix()}")
    except (tasks.OutputError, RuntimeError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


def _commit(root: Path) -> str:
    command = ["git", "rev-parse", "HEAD"]
    return subprocess.run(
        command, cwd=root, check=True, capture_output=True, text=True
    ).stdout.strip()


if __name__ == "__main__":
    sys.exit(main())
