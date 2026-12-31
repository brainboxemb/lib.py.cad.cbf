"""What all places of one component share: its name, its look and what is in it.

---
architecture: [ARCH-COMPONENT-01, ARCH-MATERIAL-01]
"""

from dataclasses import replace

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.material import Material, Materials, color_of, material_of

type Content = tuple[ir.Node, "Part | None"]
"""A solid, or a component: its place when the block ended, and its part."""


class Part:
    """One part. A component and its copies are places of the same one.

    The node is made each time that it is asked, so that a color can still change after
    the part is used in another component.

    ---
    rules: [COMPONENT-02, COMPONENT-12]
    architecture: [ARCH-MATERIAL-01]
    """

    def __init__(self, name: str, line: ir.Source) -> None:
        self.name = ir.component_name(name)
        self.linked_name: str | None = None
        self.color: str | None = None
        self.material: Material | Materials | None = None
        self._line = line
        self._contents: tuple[Content, ...] = ()

    def fill(self, contents: tuple[Content, ...]) -> None:
        """Keep what is made in the block."""
        self._contents = contents
        self._refuse_empty_look()

    def look(self, color: str | None, material: Material | Materials | None) -> None:
        """Set the color and the material, or explain what is wrong with them.

        ---
        rules: [COMPONENT-08, COMPONENT-09, COMPONENT-12]
        """
        color, _ = color_of(color), material_of(material)
        self.color, self.material = color, material
        self._refuse_empty_look()

    def node(self) -> ir.Node:
        """Return the part in the model tree, or explain that it is not finished."""
        if not self._contents:
            raise InvalidModelError(
                f"Component {self.name!r} is not finished. Make its solids in a with "
                "block, and use the component after it."
            )
        nodes = tuple(placed(node, part) for node, part in self._contents)
        look = (self.color, material_of(self.material))
        return ir.Component(self.name, nodes, *look, self.linked_name, self._line)

    def _refuse_empty_look(self) -> None:
        """Refuse a color or a material that no solid would get.

        ---
        rules: [COMPONENT-08, COMPONENT-09]
        """
        has_look = self.color or self.material
        if has_look and self._contents and all(part for _, part in self._contents):
            raise InvalidModelError(
                f"Component {self.name!r} has only components in it, and those keep "
                "their own color and material. Give it to them instead."
            )


def placed(node: ir.Node, part: Part | None) -> ir.Node:
    """Return a node with the part in it as it is now."""
    if part is None:
        return node
    if isinstance(node, ir.Move | ir.Rotate):
        return replace(node, child=placed(node.child, part))
    return part.node()
