"""Remember what is made in a with block.

---
architecture: [ARCH-COMPONENT-01]
"""

from typing import Any, ClassVar, Self

from cbf.errors import InvalidModelError


class Block:
    """The solids and components that are made while it is open.

    What is made belongs to the block that was opened last. Something that is used to
    make another thing in the same block does not count itself.

    ---
    rules: [COMPONENT-01]
    architecture: [ARCH-COMPONENT-01]
    """

    _open: ClassVar[list["Block"]] = []

    def __init__(self, is_build: bool = False) -> None:
        self.is_build = is_build
        """Whether it is the inside of build(), of which only the result counts."""
        self.made: list[Any] = []

    @classmethod
    def last(cls) -> "Block | None":
        """Return the block that is open now."""
        return cls._open[-1] if cls._open else None

    def __enter__(self) -> Self:
        Block._open.append(self)
        return self

    def __exit__(self, *_: object) -> None:
        Block._open.pop()


def add(made: Any, *used: Any) -> None:
    """Add something to the open block, in the place of what it was made of."""
    if block := Block.last():
        block.made = [
            item for item in block.made if not any(item is one for one in used)
        ]
        block.made.append(made)


def refuse_in_build() -> None:
    """Refuse a component in build() of a class of the author.

    ---
    rules: [COMPONENT-01]
    """
    outside = Block.last()
    if outside and outside.is_build:
        raise InvalidModelError(
            "build() returns one solid, so you cannot make a component in it. Use "
            "the solid itself there, and put @component above the class."
        )
