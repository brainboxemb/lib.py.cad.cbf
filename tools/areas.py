"""The three parts of this repository, each with its own rules, tests and documents."""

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
    code: tuple[str, ...]
    """Folders in base with code that refers to rules and key points."""
    style: tuple[str, ...] = ()
    """What the style check reads, from the root of the repository."""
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
    code=("src",),
    style=("src", "tests", "features", "probes", "examples"),
    overview="docs/architecture.md",
)
RUNNER = Area(
    "runner",
    ROOT,
    ROOT / "runner",
    code=(".",),
    style=("runner",),
    test_kinds=("unit",),
)
TOOLS = Area(
    "tools",
    ROOT,
    ROOT / "tools",
    code=(".",),
    style=("tools", "check.py"),
    overview="README.md",
)
AREAS = {area.name: area for area in (LIBRARY, RUNNER, TOOLS)}
