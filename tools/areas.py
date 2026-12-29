"""The three parts of this repository, each with its own rules, tests and documents.

---
architecture: [ARCH-REPO-01]
"""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).parents[1]
BUILD = ROOT / "build"
TEST_KINDS = ("unit", "integration", "structure")


@dataclass(frozen=True)
class Area:
    """Where one part keeps its files. Everything is inside base."""

    name: str
    root: Path
    base: Path
    python: tuple[str, ...]
    """The files and folders with its Python code, from the root of the repository."""
    test_kinds: tuple[str, ...] = TEST_KINDS
    """The folders in tests, one for each kind of test."""

    overview: str = ""
    """The page in base that must link to every key point."""

    @property
    def parts(self) -> tuple[str, ...]:
        """What can be checked here without a CAD program."""
        rules = ("rules",) if self.features.is_dir() else ()
        return ("style", "complexity", *self.test_kinds, *rules, "trace")

    @property
    def files(self) -> list[Path]:
        """Every Python file of this part."""
        paths = [self.root / name for name in self.python]
        folders = [file for path in paths for file in path.rglob("*.py")]
        return sorted([*folders, *(path for path in paths if path.is_file())])

    @property
    def features(self) -> Path:
        return self.base / "features"

    @property
    def tests(self) -> Path:
        return self.base / "tests"

    @property
    def api(self) -> Path:
        return self.base / "api"

    @property
    def docs(self) -> Path:
        return self.base / "docs"

    @property
    def design(self) -> Path:
        """The choices behind every function; not every part has them."""
        return self.docs / "design"

    @property
    def probes(self) -> Path:
        return self.base / "probes"

    @property
    def examples(self) -> Path:
        return self.base / "examples"

    @property
    def build(self) -> Path:
        return self.root / "build" / self.name

    @property
    def results(self) -> Path:
        return self.build / "results"


LIBRARY = Area(
    "library",
    ROOT,
    ROOT,
    python=("src", "tests", "features", "probes", "examples"),
    overview="docs/architecture.md",
)
RUNNER = Area(
    "runner",
    ROOT,
    ROOT / "runner",
    python=("runner",),
    test_kinds=("unit",),
)
TOOLS = Area(
    "tools",
    ROOT,
    ROOT / "tools",
    python=("tools", "check.py"),
    overview="README.md",
)
AREAS = {area.name: area for area in (LIBRARY, RUNNER, TOOLS)}
