"""Remove branches whose work is done: merged, or the output of a closed pull request.

`python -m tools.cleanup OWNER/REPOSITORY` only shows them; with `--delete` they go.
The workflow Cleanup runs this, also for other repositories.

---
architecture: [ARCH-CLEAN-01]
"""

import argparse
import os
import sys
from pathlib import Path

from tools.cleanup.github import delete, read
from tools.cleanup.rules import clean


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.cleanup", description=__doc__.split("\n---")[0]
    )
    parser.add_argument("repository", help="owner/name on GitHub")
    parser.add_argument(
        "--pull-request", type=int, help="only what belongs to this one"
    )
    parser.add_argument("--delete", action="store_true", help="really remove them")
    options = parser.parse_args(arguments)
    remote = f"https://github.com/{options.repository}"

    def remove(name: str, commit: str) -> None:
        delete(remote, name, commit)

    try:
        repository = read(options.repository)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
    text, well = clean(
        repository, options.pull_request, remove if options.delete else None
    )
    print(text)
    if page := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(page).open("a", encoding="utf-8") as file:
            file.write(text)
    return 0 if well else 1


if __name__ == "__main__":
    sys.exit(main())
