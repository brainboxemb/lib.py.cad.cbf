"""What a component is made of.

---
architecture: [ARCH-MATERIAL-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError


class Material:
    """What a component is made of, so that the CAD program knows its mass.

    ---
    api: [API-MATERIAL]
    rules: [COMPONENT-09]
    architecture: [ARCH-MATERIAL-01]
    """

    def __init__(self, name: str, *, density: float) -> None:
        self.node = ir.Material(name, density)


def material_of(material: Material | None) -> ir.Material | None:
    """Return the material for the model tree, or explain how to make one."""
    if material is None:
        return None
    if not isinstance(material, Material):
        raise InvalidModelError(
            "material must be a Material, as in Material('PETG', density=1.27), got "
            f"{material!r}."
        )
    return material.node


def color_of(color: str | None) -> str | None:
    """Return the color for the model tree."""
    return None if color is None else ir.color(color)


def refuse_look(name: str, look: object) -> None:
    """Refuse a color or a material for a component without solids of its own.

    ---
    rules: [COMPONENT-08, COMPONENT-09]
    """
    if look:
        raise InvalidModelError(
            f"Component {name!r} has only components in it, and those keep their own "
            "color and material. Give it to them instead."
        )
