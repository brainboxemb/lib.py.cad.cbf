"""The planner makes one part of equal components, and keeps their places.

---
architecture: [ARCH-COMPONENT-01, ARCH-UNITS-01]
"""

import pytest

from cbf import Box, Component, InvalidModelError
from cbf.backends import SolidCraft
from cbf.backends.plan import Placed, Placement
from cbf.ir import Frame


def fence(other=(1, 1, 6)):
    """Return a component with two posts in it, 5 apart."""
    with Component("Post") as post:
        Box(1, 1, 6).at(z=3)
    with Component("Fence") as model:
        post.copy()
        with Component("Post") as second:
            Box(*other).at(z=3)
        second.at(x=5)
    return model


def test_the_unit_counts_for_solids_and_for_places():
    """Checks that a model in centimeters gets its sizes and all its places in
    millimeters, also in a component.

    ---
    given: two posts of 1 x 1 x 6 cm that are 5 cm apart, with their solids 3 cm up.
    expect: >-
      one part, with a solid of 60 mm high at 30 mm, and the places 0 and 50 mm.
    """
    model = SolidCraft(units="cm").plan(fence().node)
    first, second = model.definition.parts

    assert isinstance(first, Placement)
    assert first.definition is second.definition
    (solid,) = first.definition.parts
    assert isinstance(solid, Placed)
    assert (solid.solid.height, solid.frame) == (60, Frame(origin=(0, 0, 30)))
    assert (first.frame, second.frame) == (Frame(), Frame(origin=(50, 0, 0)))


def test_two_different_parts_with_one_name_give_both_lines():
    """Checks that an author can find both components when they have one name but are
    not the same.

    ---
    given: two posts with the same name and another height, made on two lines.
    expect: a refusal with two different lines of this file.
    """
    with pytest.raises(InvalidModelError) as refusal:
        SolidCraft().plan(fence(other=(1, 1, 7)).node)

    lines = [
        int(part.split(":")[0].split(".")[0])
        for part in str(refusal.value).split("test_components.py:")[1:]
    ]
    assert len(set(lines)) == 2
