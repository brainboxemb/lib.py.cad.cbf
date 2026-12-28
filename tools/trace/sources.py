"""Read every rule, key point, probe and code reference from the repository."""

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

_RULE = re.compile(
    r"^[ \t]*@(?P<id>[A-Z]+-\d+)[ \t]*\n[ \t]*Rule:[ \t]*(?P<title>.+)$", re.M
)
_SCENARIO = re.compile(r"^[ \t]*Scenario(?: Outline)?:", re.M)
_DOC_HEADER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_DOCSTRING_HEADER = re.compile(r"^---\n(.*?)(?:\n---\s*)?\Z", re.S | re.M)
REFERENCE_KEYS = ("rules", "architecture", "probes")


@dataclass(frozen=True)
class Item:
    """A rule, key point or probe with its own id."""

    id: str
    kind: str
    title: str
    path: str
    line: int = 1
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Code:
    """A module, class or function, and the ids it refers to."""

    name: str
    path: str
    line: int
    public: bool
    references: tuple[str, ...]


def read_rules(root: Path) -> list[Item]:
    items = []
    for path in sorted((root / "features").rglob("*.feature")):
        text = path.read_text("utf-8")
        matches = list(_RULE.finditer(text))
        ends = [match.start() for match in matches[1:]] + [len(text)]
        for match, end in zip(matches, ends, strict=True):
            count = len(_SCENARIO.findall(text, match.end(), end))
            line = text.count("\n", 0, match.start("id")) + 1
            place = path.relative_to(root).as_posix()
            details = {"scenarios": count}
            title = match["title"].strip()
            items.append(Item(match["id"], "rule", title, place, line, details))
    return items


def read_key_points(root: Path) -> list[Item]:
    items = []
    for path in sorted((root / "docs").rglob("*.md")):
        header = _DOC_HEADER.match(path.read_text("utf-8"))
        if header:
            data = yaml.safe_load(header[1])
            place = path.relative_to(root).as_posix()
            items.append(Item(data["id"], "key point", data["title"], place, 1, data))
    return items


def read_probes(root: Path) -> list[Item]:
    items = []
    for path in sorted((root / "probes").glob("*.py")):
        data = _header(ast.parse(path.read_text("utf-8")))
        place = path.relative_to(root).as_posix()
        items.append(Item(data["id"], "probe", data["question"], place, 1, data))
    return items


def read_code(root: Path) -> list[Code]:
    result = []
    for folder in ("src", "tests", "tools"):
        for path in sorted((root / folder).rglob("*.py")):
            tree = ast.parse(path.read_text("utf-8"))
            place = path.relative_to(root).as_posix()
            result.append(Code(place, place, 1, False, _references(tree)))
            result.extend(_definitions(tree, place, "/frontend/" in place))
    return result


def _definitions(tree: ast.Module, place: str, frontend: bool) -> list[Code]:
    result = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef | ast.FunctionDef):
            continue
        shape = isinstance(node, ast.FunctionDef) or any(
            isinstance(base, ast.Name) and base.id == "Shape" for base in node.bases
        )
        public = frontend and shape and not node.name.startswith("_")
        result.append(Code(node.name, place, node.lineno, public, _references(node)))
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, ast.FunctionDef):
                    name = f"{node.name}.{child.name}"
                    public = frontend and _is_public_method(child.name)
                    references = _references(child)
                    result.append(Code(name, place, child.lineno, public, references))
    return result


def _is_public_method(name: str) -> bool:
    return name != "__init__" and (name.startswith("__") or not name.startswith("_"))


def _references(node: ast.AST) -> tuple[str, ...]:
    header = _header(node)
    return tuple(name for key in REFERENCE_KEYS for name in header.get(key, ()))


def _header(node: ast.AST) -> dict[str, Any]:
    header = _DOCSTRING_HEADER.search(ast.get_docstring(node) or "")
    return yaml.safe_load(header[1]) if header else {}
