"""What a component is made of.

---
architecture: [ARCH-MATERIAL-01]
"""

from enum import Enum

from cbf import ir
from cbf.errors import InvalidModelError


class Material:
    """What a component is made of, so that the CAD program knows its mass.

    ---
    api: [API-MATERIAL]
    rules: [COMPONENT-09, COMPONENT-11]
    architecture: [ARCH-MATERIAL-01]
    """

    def __init__(self, name: str, *, density: float, color: str | None = None) -> None:
        self.node = ir.Material(name, density, color)


class Materials(Enum):
    """The materials that SolidCraft and MitCAD both know.

    ---
    api: [API-MATERIALS]
    rules: [COMPONENT-10]
    architecture: [ARCH-MATERIAL-01]
    probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
    """

    STEEL = Material("Steel", density=7.85)
    STAINLESS_STEEL = Material("Stainless Steel", density=8.0)
    CAST_IRON = Material("Cast Iron", density=7.2)
    ALUMINUM = Material("Aluminum", density=2.7)
    COPPER = Material("Copper", density=8.96)
    BRASS = Material("Brass", density=8.5)
    TITANIUM = Material("Titanium", density=4.43)
    ABS = Material("ABS Plastic", density=1.06)
    NYLON = Material("Nylon", density=1.14)
    PLA = Material("PLA", density=1.24)
    POLYCARBONATE = Material("Polycarbonate", density=1.2)
    GLASS = Material("Glass", density=2.5)


def material_of(material: Material | Materials | None) -> ir.Material | None:
    """Return the material for the model tree, or explain how to make one."""
    if material is None:
        return None
    if isinstance(material, Materials):
        material = material.value
    if not isinstance(material, Material):
        raise InvalidModelError(
            "material must be a Material, as in Materials.STEEL or "
            f"Material('PETG', density=1.27), got {material!r}."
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
