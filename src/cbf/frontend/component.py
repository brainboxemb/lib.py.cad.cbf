"""A part with a name, which can be in a design more than once.

---
architecture: [ARCH-COMPONENT-01, ARCH-COPY-01]
complexity: medium
reason: A list of short methods, each easy to follow.
"""

from copy import copy
from typing import Any, NoReturn, Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend import placement
from cbf.frontend.blocks import Block, add, refuse_in_build
from cbf.frontend.material import Material, Materials
from cbf.frontend.operands import refuse_opening
from cbf.frontend.part import Part, placed
from cbf.frontend.solid.solid import ORIGIN, Solid
from cbf.frontend.source import model_line


class Component:
    """A part with a name. Make its solids, and the components in it, in a with block.

    ---
    api: [API-COMPONENT]
    rules: [COMPONENT-01, COMPONENT-03, COMPONENT-08, COMPONENT-09]
    architecture: [ARCH-COMPONENT-01, ARCH-MATERIAL-01]
    """

    is_opening = False

    def __init__(
        self,
        name: str,
        *,
        color: str | None = None,
        material: Material | Materials | None = None,
    ) -> None:
        self._part = Part(name, model_line())
        self._part.look(color, material)
        self._name = self._part.name
        self._block: Block | None = None
        self._placed: ir.Node | None = None
        self.origin = ORIGIN
        refuse_in_build()
        add(self)

    def __enter__(self) -> Self:
        if self._block:
            raise InvalidModelError(
                f"Component {self._name!r} has a with block already. Use copy() for a "
                "second one."
            )
        self._block = Block().__enter__()
        return self

    def __exit__(self, problem: object, *_: object) -> None:
        self._block.__exit__()
        if problem:
            return
        made = self._block.made
        if not made:
            raise InvalidModelError(f"Nothing is made in component {self._name!r}.")
        refuse_opening(*made)
        self._part.fill(
            tuple(
                (item._placed, item._part)
                if isinstance(item, Component) and item.node
                else (item.node, None)
                for item in made
            )
        )
        self._placed = self._part.node()

    @property
    def node(self) -> ir.Node:
        """The component in the model tree, when its with block is over."""
        return placed(self._placed, self._part)

    @node.setter
    def node(self, node: ir.Node) -> None:
        self._placed = node

    @property
    def color(self) -> str | None:
        """The color of its solids, at every place. You can change it at any time.

        ---
        rules: [COMPONENT-08, COMPONENT-12]
        """
        return self._part.color

    @color.setter
    def color(self, color: str | None) -> None:
        self._part.look(color, self._part.material)

    @property
    def material(self) -> Material | Materials | None:
        """What its solids are made of. You can change it at any time.

        ---
        rules: [COMPONENT-09, COMPONENT-12]
        """
        return self._part.material

    @material.setter
    def material(self, material: Material | Materials | None) -> None:
        self._part.look(self._part.color, material)

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Put this component with its origin at a position, wherever it was.

        ---
        api: [API-COMPONENT-AT]
        """
        placement.put(self, x, y, z)
        return self

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Move this component by a distance, from where it is now.

        ---
        api: [API-COMPONENT-MOVE]
        """
        placement.move(self, x, y, z)
        return self

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Rotate this component around its own origin.

        ---
        api: [API-COMPONENT-ROTATE]
        """
        placement.turn(self, x, y, z)
        return self

    def copy(self) -> Self:
        """Return the same part once more, at the same place.

        ---
        api: [API-COMPONENT-COPY]
        rules: [COMPONENT-02]
        """
        self.node  # noqa: B018 - it refuses a component that is not finished.
        second = copy(self)
        add(second)
        return second

    def _refuse(self, *_: object) -> NoReturn:
        """Refuse to change one place of a part from the outside.

        ---
        rules: [COMPONENT-04]
        probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
        """
        raise InvalidModelError(
            f"{self._name!r} is a component, and +, - and & work on solids. Use them "
            "on the solids in its with block or in build()."
        )

    __add__ = __radd__ = __sub__ = __rsub__ = __and__ = __rand__ = _refuse

    def __getattr__(self, name: str) -> Any:
        """Explain why a component has no fillet and other things of a solid.

        ---
        rules: [COMPONENT-04]
        """
        if not name.startswith("_") and hasattr(Solid, name):
            raise InvalidModelError(
                f"{self._name!r} is a component, and {name} works on a solid. Use it "
                "on a solid in its with block or in build()."
            )
        raise AttributeError(f"Component has no {name!r}.")
