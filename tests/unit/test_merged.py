"""CBF follows faces in SolidCraft only when an edge of the result is chosen later.

---
architecture: [ARCH-EDGE-01]
"""

import pytest

from cbf import Box, Cylinder, Edges, Linear
from cbf.backends import SolidCraft
from cbf.backends.solidcraft.merged import combinations_to_follow

PLATE = Box(60, 40, 10)
RAIL = Box(60, 10, 10).at(y=25)
ROUNDED = PLATE.fillet(2, Edges.around(PLATE.top))
PIN = Cylinder(d=6, h=30)
PINS = PIN.pattern(Linear(3, x=15))


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        (PLATE + RAIL, 0),
        (ROUNDED + RAIL, 0),
        (ROUNDED - PINS, 0),
        ((PLATE + RAIL).fillet(2, Edges.around(PLATE.top)), 1),
        ((PLATE + (RAIL - PINS)).fillet(2, Edges.around(PLATE.top)), 3),
        (((PLATE + RAIL).fillet(2, Edges.around(PLATE.top))) - PINS, 1),
    ],
)
def test_faces_are_followed_only_before_a_chosen_edge(model, expected):
    """Checks for which combinations of bodies CBF asks SolidCraft about the faces.
    Every such combination costs several questions, so a model that only rounds edges
    before it combines must not pay for them.

    ---
    given: >-
      models that choose no edge, choose one before they combine, or after it, also with
      a combination inside the tool and with a pattern.
    expect: >-
      only the combinations that a chosen edge comes after are followed. A pattern that
      is cut away counts twice: the cut, and the pattern of that cut.
    rules: [EDGE-05]
    """
    commands = SolidCraft().translate(model.node)

    assert len(combinations_to_follow(commands)) == expected
