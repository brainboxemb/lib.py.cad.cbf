"""Read everything with an id, and every code reference, of one area."""

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from tools.areas import Area

_RULE = re.compile(
    r"^[ \t]*@(?P<id>[A-Z]+-\d+)[ \t]*\n[ \t]*Rule:[ \t]*(?P<title>.+)$", re.M
)
_SCENARIO = re.compile(r"^[ \t]*Scenario(?: Outline)?:", re.M)
_DOC_HEADER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_DOCSTRING_HEADER = re.compile(r"^---\n(.*?)(?:\n---\s*)?\Z", re.S | re.M)
_LINK = re.compile(r"\]\(([^)#:]+)[^)]*\)")
_TEST = re.compile(r"\ATest: (?P<test>.+?)\nExpect: (?P<expect>.+)\Z", re.S)
REFERENCE_KEYS = ("api", "rules", "architecture", "probes")


@dataclass(frozen=True)
class Item:
    """A key point, API definition, rule, test file or probe."""

    id: str
    kind: str
    title: str
    path: str
    line: int = 1
    references: tuple[str, ...] = ()
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Code:
    """A module, class or function, and the ids it refers to."""

    name: str
    path: str
    line: int
    references: tuple[str, ...]


def read_items(area: Area) -> list[Item]:
    """Return everything that can be referred to."""
    return [
        *_key_points(area),
        *_api(area),
        *_rules(area),
        *_examples(area),
        *_tests(area),
        *_probes(area),
    ]


def read_code(area: Area) -> list[Code]:
    """Return every module, class and function that is not a test."""
    result = []
    for folder in area.code:
        for path in sorted((area.base / folder).rglob("*.py")):
            if path.is_relative_to(area.tests):
                continue
            tree = ast.parse(path.read_text("utf-8"))
            place = _place(area, path)
            result.append(Code(place, place, 1, _references(_header(tree))))
            result.extend(_definitions(tree, place))
    return result


def _key_points(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.docs.rglob("*.md")):
        header = _DOC_HEADER.match(path.read_text("utf-8"))
        if header:
            data = yaml.safe_load(header[1])
            proof = tuple(data.get("proven_by") or ())
            place = _place(area, path)
            title = data["title"]
            items.append(Item(data["id"], "key point", title, place, 1, proof, data))
    return items


def read_overview(area: Area) -> set[str]:
    """Return the files that the overview of the key points links to."""
    page = area.base / area.overview
    links = _LINK.findall(page.read_text("utf-8"))
    files = [(page.parent / link).resolve() for link in links]
    root = area.root.resolve()
    return {
        path.relative_to(root).as_posix() for path in files if path.is_relative_to(root)
    }


def _api(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.api.rglob("*.yml")):
        data = yaml.safe_load(path.read_text("utf-8"))
        title = f"{data['name']}: {data['summary']}"
        references = _references(data)
        place = _place(area, path)
        details = {**data, "place": _inside(area.api, path)}
        items.append(Item(data["id"], "api", title, place, 1, references, details))
    return items


def _rules(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.features.rglob("*.feature")):
        text = path.read_text("utf-8")
        matches = list(_RULE.finditer(text))
        ends = [match.start() for match in matches[1:]] + [len(text)]
        for match, end in zip(matches, ends, strict=True):
            details = {
                "scenarios": len(_SCENARIO.findall(text, match.end(), end)),
                "place": _inside(area.features, path),
            }
            line = text.count("\n", 0, match.start("id")) + 1
            title = match["title"].strip()
            place = _place(area, path)
            items.append(Item(match["id"], "rule", title, place, line, (), details))
    return items


def _examples(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.examples.rglob("*.py")):
        tree = ast.parse(path.read_text("utf-8"))
        title = _purpose(tree)
        references = _references(_header(tree))
        place = _place(area, path)
        details = {"place": _inside(area.examples, path)}
        items.append(Item(place, "example", title, place, 1, references, details))
    return items


def _tests(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.tests.rglob("test_*.py")):
        tree = ast.parse(path.read_text("utf-8"))
        folder = path.relative_to(area.tests).parts[0]
        details = {
            "kind": folder if folder in area.test_kinds else "",
            "tests": [
                _test(node)
                for node in ast.walk(tree)
                if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
            ],
        }
        references = _references(_header(tree))
        place = _place(area, path)
        title = _purpose(tree)
        items.append(Item(place, "test", title, place, 1, references, details))
    return items


def _test(node: ast.FunctionDef) -> dict[str, Any]:
    """Read what one test does and what it expects; empty when it does not say."""
    match = _TEST.match(ast.get_docstring(node) or "")
    texts = match.groupdict() if match else {"test": "", "expect": ""}
    texts = {key: " ".join(text.split()) for key, text in texts.items()}
    return {"name": node.name, "line": node.lineno, **texts}


def _probes(area: Area) -> list[Item]:
    items = []
    for path in sorted(area.probes.glob("*.py")):
        data = _header(ast.parse(path.read_text("utf-8")))
        place = _place(area, path)
        items.append(Item(data["id"], "probe", data["question"], place, 1, (), data))
    return items


def _definitions(tree: ast.Module, place: str) -> list[Code]:
    result = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef | ast.FunctionDef):
            result.append(_code(node, node.name, place))
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, ast.FunctionDef):
                    result.append(_code(child, f"{node.name}.{child.name}", place))
    return result


def _code(node: ast.ClassDef | ast.FunctionDef, name: str, place: str) -> Code:
    return Code(name, place, node.lineno, _references(_header(node)))


def _purpose(tree: ast.Module) -> str:
    """Return the text of a file above its header."""
    text = _DOCSTRING_HEADER.sub("", ast.get_docstring(tree) or "")
    return " ".join(text.split())


def _place(area: Area, path: Path) -> str:
    return path.relative_to(area.root).as_posix()


def _inside(folder: Path, path: Path) -> str:
    """Name a file by its place in a folder, to compare api/ with features/."""
    return path.relative_to(folder).with_suffix("").as_posix()


def _references(header: dict[str, Any]) -> tuple[str, ...]:
    return tuple(name for key in REFERENCE_KEYS for name in header.get(key) or ())


def _header(node: ast.AST) -> dict[str, Any]:
    header = _DOCSTRING_HEADER.search(ast.get_docstring(node) or "")
    return yaml.safe_load(header[1]) if header else {}
