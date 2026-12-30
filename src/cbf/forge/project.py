"""Read `proj.yml`, which says where a model finds the models that it imports.

It is a small part of YAML: one name with a list of folders. CBF needs no other
library, and also runs inside programs that have none, so it reads this part itself and
refuses the rest.

---
architecture: [ARCH-IMPORT-01]
"""

import json
import re

from cbf.errors import InvalidModelError

FILE = "proj.yml"
NAME = "import_paths"

_QUOTED = r"""'(?:[^']|'')*'|"(?:[^"\\]|\\.)*\""""
_PLAIN = r"""(?:-(?=\S)|[^\s\-?:,\[\]{}#&*!|>'"%@`])"""
_COMMENT = r"\s*(?:(?:^|\s)#.*)?"
_ITEM = re.compile(rf"\s*-\s+({_QUOTED}|{_PLAIN}(?:(?!\s#|:\s|:$).)*?){_COMMENT}")
_START = re.compile(rf"{NAME}\s*:(?:\s+\[(.*)\])?{_COMMENT}")
_IN_BRACKETS = re.compile(
    rf"\s*({_QUOTED}|{_PLAIN}(?:(?!\s#|:\s)[^,\[\]{{}}])*?)\s*(?:,|$)"
)


def read_import_paths(text: str) -> list[str]:
    """Return the folders in the text of a `proj.yml`, as they are written there."""
    folders: list[str] | None = None
    is_open = False  # whether lines with a folder can follow
    for number, line in enumerate(text.splitlines(), 1):
        if re.fullmatch(_COMMENT, line):
            continue
        if folders is None and (start := _START.fullmatch(line)):
            folders = _in_brackets(start[1] or "", number)
            is_open = start[1] is None
        elif folders is not None and is_open and (item := _ITEM.fullmatch(line)):
            folders.append(_text(item[1], number))
        else:
            raise _mistake(number)
    return folders or []


def _in_brackets(text: str, number: int) -> list[str]:
    folders, place = [], 0
    while text[place:].strip():
        item = _IN_BRACKETS.match(text, place)
        if item is None:
            raise _mistake(number)
        folders.append(_text(item[1], number))
        place = item.end()
    return folders


def _text(written: str, number: int) -> str:
    if written.startswith("'"):
        return written[1:-1].replace("''", "'")
    if written.startswith('"'):
        try:
            return str(json.loads(written))
        except ValueError:
            raise _mistake(number) from None
    return written


def _mistake(number: int) -> InvalidModelError:
    return InvalidModelError(
        f"{FILE}, line {number}: only {NAME} can be here, with one folder on each "
        "line, such as `- ../star_knob`."
    )
