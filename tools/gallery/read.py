"""Read the examples and what the CAD programs made of them.

---
architecture: [ARCH-OUT-01]
"""

import json
from pathlib import Path

from tools.areas import Area
from tools.gallery.page import DESIGN_ENDINGS, NAMES, Example
from tools.trace.sources import Item, read_items


def read(area: Area, output: Path) -> list[Example]:
    """Combine the example files with the results of every CAD program."""
    items = {item.id: item for item in read_items(area)}
    return [
        _example(area, items, item, output)
        for item in items.values()
        if item.kind == "example"
    ]


def _example(area: Area, items: dict[str, Item], item: Item, output: Path) -> Example:
    place = item.details["place"]
    files = _files(output / place)
    results = {
        program: {
            "commands": json.loads(files[f"{program}/commands.json"]),
            **json.loads(files[f"{program}/measurements.json"]),
        }
        for program in NAMES
        if f"{program}/measurements.json" in files
    }
    return Example(
        name=place,
        title=item.title,
        code=(area.root / item.path).read_text("utf-8"),
        results=results,
        files=files,
        path=item.path,
        api={
            items[name].details["name"]: items[name].path
            for name in item.references
            if name in items
        },
        differs=item.details["differs"],
    )


def _files(folder: Path) -> dict[str, bytes]:
    """Read only the files that we expect, so nothing else reaches the output."""
    places = ["model.json"]
    for program, ending in DESIGN_ENDINGS.items():
        design = folder.name + ending
        step = folder.name + ".step"
        names = ("picture.png", "measurements.json", "commands.json", design, step)
        places.extend(f"{program}/{name}" for name in names)
    return {
        place: (folder / place).read_bytes()
        for place in places
        if (folder / place).is_file()
    }
