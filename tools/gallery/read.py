"""Read the examples and what the CAD programs made of them."""

import json
from pathlib import Path

from tools.areas import Area
from tools.gallery.page import NAMES, Example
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
    results, pictures = {}, {}
    for program in NAMES:
        result = output / program / f"{place}.json"
        if result.exists():
            results[program] = json.loads(result.read_text("utf-8"))
        picture = result.with_suffix(".png")
        if picture.exists():
            pictures[program] = picture.read_bytes()
    return Example(
        name=place,
        title=item.title,
        code=(area.root / item.path).read_text("utf-8"),
        results=results,
        pictures=pictures,
        path=item.path,
        api={
            items[name].details["name"]: items[name].path
            for name in item.references
            if name in items
        },
    )
