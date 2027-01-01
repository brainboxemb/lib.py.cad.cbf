"""Write the page with the whole API, and where you use every option.

---
architecture: [ARCH-TRACE-01]
"""

import re
from itertools import groupby
from typing import TYPE_CHECKING

from tools.trace.sources import Item

if TYPE_CHECKING:
    from tools.trace.links import Trace

# The order of the page, and what you do with the things in a folder.
_FOLDERS = {
    "solid/shapes": "You make a solid with these.",
    "solid/operations": "You call these on a solid.",
    "solid/operations/hole_params": "You only give these to `hole`.",
    "solid/steps": "You define a step with these, and add it to a solid with `+`.",
    "solid/edges": "You choose edges or a face with these, for an operation.",
    "solid/placement": "You call these on a solid, to move or turn it.",
    "sketch": "You draw on this.",
    "sketch/shapes": "You draw these on a sketch.",
    "sketch/outline": "You call these on an outline, one after the other.",
    "sketch/operations": "You call these on what you drew, or on the sketch.",
    "sketch/placement": "You call these on a shape on a sketch, to move or turn it.",
    "geometry": "You give these to something else. By themselves they do nothing.",
    "component": "You make a part with these, and say what it is made of.",
    "component/operations": "You call these on a component.",
    "component/placement": "You call these on a component, to move or turn it.",
    "parameter": "You make sizes that you can change in the CAD program.",
    "parameter/cadmath": "You calculate with parameters.",
    "helpers": "Short calculations.",
    "forge": "You load, build and measure a model with these.",
    "forge/results": "You get these back. You do not make them yourself.",
}
# A type that stands for more than one definition.
_GROUPS = {
    "Layout": ("Linear", "Rectangular", "Circular"),
    "Backend": ("SolidCraft", "MitCad"),
    "Edges": ("Edges.along", "Edges.around", "Edges.between"),
    "FaceOfThis": ("this",),
}


def write(trace: "Trace") -> str:
    """Return the whole page; everything but the folders comes from the definitions."""
    order = list(_FOLDERS)
    items = sorted(
        trace.of_kind("api"),
        key=lambda item: (
            order.index(_folder(item)) if _folder(item) in order else len(order),
            item.path,
        ),
    )
    users = _users(items)
    lines = [
        "# The API of CBF",
        "",
        "Every name links to its definition: parameters, units, limits and an example.",
        "This page is made from the definitions. Do not change it by hand.",
    ]
    for folder, group in groupby(items, _folder):
        found = list(group)
        lines += ["", f"## {folder or 'Other'}", ""]
        if folder in _FOLDERS:
            lines += [_FOLDERS[folder], ""]
        has_users = any(users[item.id] for item in found)
        head = ["Name", "What it is", *(["Used by"] if has_users else [])]
        lines += [_row(head), _row(["---"] * len(head))]
        for item in found:
            cells = [_link(item), " ".join(item.details["summary"].split())]
            if has_users:
                cells.append(", ".join(map(_link, users[item.id])))
            lines.append(_row(cells))
    return "\n".join(lines) + "\n"


def _users(items: list[Item]) -> dict[str, list[Item]]:
    """Find the functions that take something, by the types of their parameters."""
    users: dict[str, list[Item]] = {item.id: [] for item in items}
    for user in items:
        types = " ".join(str(p["type"]) for p in user.details.get("parameters") or ())
        words = set(re.findall(r"\w+", types))
        names = {name for word in words for name in _GROUPS.get(word, (word,))}
        for item in items:
            if item is not user and _name(item) in names:
                users[item.id].append(user)
    return users


def _folder(item: Item) -> str:
    return str(item.details["place"]).rpartition("/")[0]


def _name(item: Item) -> str:
    """Name a function as you find it in a model, such as Solid.split or a - b."""
    if " " in item.details["name"]:
        return str(item.details["name"])
    return re.sub(r"^cbf\.((forge|backends|helpers)\.)?", "", item.details["code"])


def _link(item: Item) -> str:
    return f"[`{_name(item)}`]({item.details['place']}.yml)"


def _row(cells: list[str]) -> str:
    return f"| {' | '.join(cell.replace('|', '\\|') for cell in cells)} |"
