"""A tapped hole names its thread, and the program knows the sizes.

---
api: [API-HOLE, API-THREAD]
architecture: [ARCH-HOLE-01]
rules: [HOLE-05]
"""

import pytest

from cbf import Box, Countersink, InvalidModelError, Thread
from cbf.backends import MitCad, SolidCraft


def test_a_thread_is_in_millimeters_in_every_model():
    """Checks that M6 stays M6 when the numbers of the model are centimeters, and that
    its head is compared in the same unit.

    ---
    given: a tapped hole with a head of 0.8, and one of 0.5, in centimeters.
    expect: the first one is M6 with a head of 8 mm; the second one is refused.
    """
    plate = Box(6, 4, 1)
    fits = plate.hole(plate.top, Thread("M6"), head=Countersink(0.8))
    narrow = plate.hole(plate.top, Thread("M6"), head=Countersink(0.5))

    hole = SolidCraft(units="cm").plan(fits.node)

    assert (hole.thread.name, hole.head.diameter) == ("M6", 8)
    with pytest.raises(InvalidModelError, match="wider than the hole"):
        SolidCraft(units="cm").plan(narrow.node)


def test_a_program_chooses_the_bore_of_a_thread():
    """Checks that SolidCraft gets no diameter, because it would use that as the drill.

    ---
    given: a tapped hole.
    expect: a thread without a diameter in SolidCraft, and with a thread in MitCAD.
    """
    plate = Box(60, 40, 10)
    tapped = plate.hole(plate.top, Thread("M6", modeled=True))

    params = _last(tapped, SolidCraft)
    assert (params["thread"], params["modeled"]) == ("M6", True)
    assert "diameter" not in params
    thread = _last(tapped, MitCad)["def"]["thread"]
    assert thread == {"designation": "M6", "modeled": True}


def _last(solid, backend):
    """Return the last command that a backend sends for a solid."""
    return backend().translate(solid.node)[-1].params
