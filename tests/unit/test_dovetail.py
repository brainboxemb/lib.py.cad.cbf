"""The outline of a dovetail keeps its room, and what does not fit is refused.

---
architecture: [ARCH-DOVETAIL-01]
"""

import re

import pytest

from cbf import Box, Dovetail, InvalidModelError, Parameter

LIP = {"clearance": 0.2, "lip": 0.8}


@pytest.mark.parametrize(
    ("sizes", "ends", "message"),
    [
        (
            {**LIP, "chamfer": 0.2},
            {"lead": 0.3},
            "The lip of the rail is too short at its lead for a chamfer of 0.2. "
            "It must be less than 0.188.",
        ),
        ({**LIP, "neck": 0.1}, {"lead": 1.5}, "too short for a lead of 1.5"),
        ({**LIP, "taper": 45}, {}, "taper must be less than 45"),
        ({"clearance": 0.2, "angle": 0}, {}, "angle must be between 0 and 90"),
        ({**LIP, "neck": -1}, {}, "neck must be 0 or more"),
    ],
)
def test_the_message_names_what_does_not_fit(sizes, ends, message):
    """Checks that an author can tell which size to change.

    ---
    given: a rail of 12 x 2 with one size that does not go with the others.
    expect: the part, the size and what fits, when there is something that fits.
    """
    with pytest.raises(InvalidModelError, match=re.escape(message)):
        _ = Dovetail(12, 2, **sizes).rail(16, **ends).node


def test_a_size_that_may_be_left_out_follows_a_parameter_unless_it_is_0():
    """Checks that no size silently stops following its parameter. At 0 the line
    or the corner is not in the drawing, so the CAD program cannot bring it back.

    ---
    given: a lip and a lead of a parameter, once with a value and once with 0.
    expect: the first is made, and the other is refused.
    """
    made = Dovetail(12, 2, clearance=0.2, lip=Parameter(0.8))
    assert made.rail(16, lead=Parameter(0.3)).node

    with pytest.raises(InvalidModelError, match="lip follows a parameter that is 0"):
        Dovetail(12, 2, clearance=0.2, lip=Parameter(0))
    with pytest.raises(InvalidModelError, match="lead follows a parameter that is 0"):
        made.rail(16, lead=Parameter(0))


def test_a_slide_makes_more_than_one_part():
    """Checks that rails of one slide are separate solids.

    ---
    given: two rails and a groove of the same slide.
    expect: moving one leaves the other where it is, and each fits in a model.
    """
    slide = Dovetail(12, 2, clearance=0.2)
    first, second = slide.rail(16), slide.rail(16)
    first.move(x=5)

    assert first.node != second.node
    assert (Box(20, 30, 6) - slide.groove(16) + second).node
