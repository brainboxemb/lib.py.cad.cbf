"""Put a solid or a component somewhere else, together with its origin.

---
architecture: [ARCH-COPY-01]
"""

from typing import Protocol

from cbf import ir
from cbf.ir.values import Vector, vector


class Placeable(Protocol):
    """Something with a place."""

    node: ir.Node
    origin: Vector


def move(item: Placeable, x: float, y: float, z: float) -> None:
    """Move something by a distance, from where it is now."""
    node = ir.Move(item.node, (x, y, z))
    ox, oy, oz = item.origin
    dx, dy, dz = node.offset
    item.node = node
    item.origin = (ox + dx, oy + dy, oz + dz)


def put(item: Placeable, x: float, y: float, z: float) -> None:
    """Put something with its origin at a position."""
    target = vector((x, y, z), "position")
    tx, ty, tz = target
    ox, oy, oz = item.origin
    item.node = ir.Move(item.node, (tx - ox, ty - oy, tz - oz))
    item.origin = target


def turn(item: Placeable, x: float, y: float, z: float) -> None:
    """Turn something around its own origin."""
    item.node = ir.Rotate(item.node, (x, y, z), item.origin)
