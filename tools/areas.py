"""The two parts of this repository, each with its own rules, tests and documents."""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).parents[1]
BUILD = ROOT / "build"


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

    @property
    def features(self) -> Path:
        return self.base / "features"

    @property
    def tests(self) -> Path:
        return self.base / "tests"

    @property
    def docs(self) -> Path:
        return self.base / "docs"

    @property
    def probes(self) -> Path:
        return self.base / "probes"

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
    code=("src", "tests"),
    style=("src", "tests", "features", "probes", "examples"),
)
TOOLS = Area("tools", ROOT, ROOT / "tools", code=(".",), style=("tools", "check.py"))
