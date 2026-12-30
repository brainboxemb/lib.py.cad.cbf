"""The two sides of a solid that was split.

---
architecture: [ARCH-SPLIT-01, ARCH-COMPONENT-01]
"""

from collections.abc import Callable
from functools import cached_property

from cbf.errors import InvalidModelError


class Split[Side]:
    """Two solids. A side is only made when you ask for it, and then stays the same one.

    So in a component, a side that you do not use is not there.

    ---
    rules: [SPLIT-02]
    architecture: [ARCH-SPLIT-01]
    """

    def __init__(self, make: Callable[[bool], Side]) -> None:
        self._make = make

    @cached_property
    def positive(self) -> Side:
        """The side that the plane faces."""
        return self._make(True)

    @cached_property
    def negative(self) -> Side:
        """The other side."""
        return self._make(False)

    def __getattr__(self, name: str) -> object:
        """Explain that this is not a solid yet."""
        if name.startswith("_"):
            raise AttributeError(name)
        raise InvalidModelError(
            f"A split has no {name!r}. Choose a side first: positive or negative."
        )
