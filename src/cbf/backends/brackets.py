"""Read text in which brackets hold other text of the same kind.

---
architecture: [ARCH-EDGE-01]
"""


def split(text: str, mark: str) -> list[str]:
    """Split a text at a mark, but not inside brackets."""
    parts, depth = [""], 0
    for letter in text:
        depth += (letter in "([{") - (letter in ")]}")
        if depth == 0 and letter == mark:
            parts.append("")
        else:
            parts[-1] += letter
    return parts
