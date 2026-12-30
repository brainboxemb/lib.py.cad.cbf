"""A text becomes the same letters in both programs.

---
api: [API-TEXT]
architecture: [ARCH-TEXT-01]
rules: [TEXT-02, TEXT-03]
"""

import pytest

from cbf import Circle, Linear, Plane, Sketch, Text
from cbf.backends import MitCad, SolidCraft


def drawn(draw, backend=MitCad):
    """Return the commands that draw on a sketch, one list for every sketch."""
    with Sketch(Plane.XY) as sketch:
        draw()
    sketches = []
    for one in backend().translate(sketch.extrude(5).node):
        is_new = one.params.get("def", {}).get("type") == "sketch"
        if is_new or one.name == "sketch.create":
            sketches.append([])
        elif one.name.startswith("sketch.") and one.name != "sketch.finish":
            sketches[-1].append(one)
    return sketches


def test_mitcad_gets_the_outlines_of_the_default_font():
    """Checks that MitCAD gets closed outlines in parts of the height of a capital, and
    uses them also on a computer that has the font.

    ---
    given: an O of 10 mm high without a font.
    expect: two contours that end where they begin, a bit higher than a capital.
    """
    ((letter,),) = drawn(lambda: Text("O", height=10))
    letters = letter.params["glyphs"]
    (glyph,) = letters["glyphs"]

    assert letters["own"]
    assert len(glyph["contours"]) == 2
    for contour in glyph["contours"]:
        ends = [piece[-1] for piece in contour]
        assert [piece[0] for piece in contour] == [ends[-1], *ends[:-1]]
    top = max(y for piece in glyph["contours"][0] for _, y in piece)
    assert top == pytest.approx(1.015, abs=0.001)


def test_a_font_with_a_name_is_left_to_the_program():
    """Checks that CBF gives no outlines for a font that the author names.

    ---
    given: a text in bold letters of an installed font.
    expect: both programs get the name of the family and bold, and no outlines.
    """
    for backend in (SolidCraft, MitCad):
        ((letter,),) = drawn(
            lambda: Text("O", height=10, font="Arial", bold=True), backend
        )
        assert (letter.params["font"], letter.params["bold"]) == ("Arial", True)
        assert "glyphs" not in letter.params


@pytest.mark.parametrize("backend", [SolidCraft, MitCad])
def test_every_copy_of_a_text_has_a_sketch_of_its_own(backend):
    """Checks that the program does not repeat a text, but does repeat the circle that
    is in the same pattern.

    ---
    given: a pattern of three places with a text and a circle.
    expect: one sketch with the circles, and then one for each text, 10 apart.
    """
    shapes, *texts = drawn(
        lambda: (Text("O", height=5) + Circle(d=2).at(9)).pattern(Linear(3, y=10)),
        backend,
    )

    assert "pattern" in shapes[-1].name
    assert [one.params["at"] for (one,) in texts] == [[0, 0], [0, 10], [0, 20]]
