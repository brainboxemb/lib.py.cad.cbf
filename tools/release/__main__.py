"""Release the newest version in CHANGELOG.md, when it has no tag yet.

`python -m tools.release` only shows what it would do; with `--publish` it makes the tag
and the release on GitHub, of the commit that is checked out. The workflow Release
runs this.

---
architecture: [ARCH-RELEASE-01]
"""

import argparse
import subprocess
import sys

from tools.areas import ROOT
from tools.release.changelog import newest


def run(*command: str, text: str | None = None) -> str:
    done = subprocess.run(
        command, cwd=ROOT, input=text, capture_output=True, text=True, check=False
    )
    if done.returncode:
        raise RuntimeError(f"{' '.join(command[:3])}: {done.stderr.strip()}")
    return done.stdout.strip()


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.release", description=__doc__.split("\n---")[0]
    )
    parser.add_argument("--publish", action="store_true", help="really release it")
    options = parser.parse_args(arguments)
    try:
        version = newest((ROOT / "CHANGELOG.md").read_text("utf-8"))
        if not version:
            print("The changelog has no version yet.")
            return 0
        tag = f"v{version.number}"
        if run("git", "ls-remote", "--tags", "origin", f"refs/tags/{tag}"):
            print(f"{tag} is released already.")
            return 0
        commit = run("git", "rev-parse", "HEAD")
        print(f"{tag} is new, and becomes a release of {commit}.")
        if options.publish:
            title = f"--title=CBF {version.number}"
            create = ("gh", "release", "create", tag, f"--target={commit}", title)
            print(run(*create, "--notes-file=-", text=version.notes))
    except (RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
