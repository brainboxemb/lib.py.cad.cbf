"""The examples page groups the examples and reports what went wrong.

---
rules: [OUT-03]
architecture: [ARCH-TRACE-01]
complexity: medium
reason: Each test needs the results of an example in its own words.
"""

import json

import pytest

from tools.areas import Area
from tools.gallery import page
from tools.gallery.read import read

CUBE = '''"""A <cube>.

---
api: [API-BOX]
"""
'''
NOTED = CUBE.replace(
    "api: [API-BOX]",
    "api: [API-BOX]\ndiffers: {volume: 0.1, reason: Another drill.}",
)
BOX = "{id: API-BOX, name: Box, summary: A box., rules: [BOX-01]}"


def _write(root, program, volume, problem="", width=1):
    folder = root / "out" / "solid" / "cube" / program
    folder.mkdir(parents=True)
    solid = {"volume": volume, "minimum": [0, 0, 0], "maximum": [width, 1, 1]}
    result = {"solids": [solid], "problem": problem}
    (folder / "measurements.json").write_text(json.dumps(result), encoding="utf-8")
    (folder / "commands.json").write_text("[]", encoding="utf-8")
    (folder / "picture.png").write_bytes(b"PNG")
    (folder / "session.log").write_text("noise", encoding="utf-8")


def _read(root, cube=CUBE):
    for name, text in {"examples/solid/cube.py": cube, "api/box.yml": BOX}.items():
        (root / name).parent.mkdir(parents=True)
        (root / name).write_text(text, encoding="utf-8")
    area = Area("library", root, root, python=())
    (example,) = read(area, root / "out")
    return example


def test_equal_results_give_no_problem(tmp_path):
    """Checks that the page accepts the small rounding differences that two CAD programs
    always have.

    ---
    given: two volumes that differ by a rounding error, and a title with < and >.
    expect: no problem, and the title is safe to show in HTML.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0 + 1e-12)

    example = _read(tmp_path)

    assert example.problems == []
    assert "A &lt;cube&gt;." in page.html([example])


def test_different_volumes_are_a_problem(tmp_path):
    """Checks that the page points it out when the CAD programs make a different solid
    of the same example.

    ---
    given: a volume of 1.0 in one CAD program and 1.1 in the other.
    expect: a problem that says that the programs do not agree.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.1)

    assert _read(tmp_path).problems == ["the CAD programs do not agree"]


def test_a_noted_difference_is_explained(tmp_path):
    """Checks that a difference that is right is no problem, and that the page tells the
    reader why the CAD programs differ.

    ---
    given: volumes of 1.0 and 1.1, and an example that notes 0.1 with a reason.
    expect: no problem, and the reason on the page.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.1)

    example = _read(tmp_path, NOTED)

    assert example.problems == []
    assert "differ by 0.100 mm³, as expected. Another drill." in page.html([example])


@pytest.mark.parametrize(
    ("volume", "width", "problem"),
    [
        (1.2, 1, "the CAD programs differ in another way than the example notes"),
        (1.1, 2, "the CAD programs differ in another way than the example notes"),
        (1.0, 1, "the CAD programs agree, but the example notes a difference"),
    ],
)
def test_only_the_noted_difference_is_accepted(tmp_path, volume, width, problem):
    """Checks that a noted difference does not hide another mistake in the example.

    ---
    given: >-
      an example that notes 0.1, while the volume differs by 0.2, the size differs too,
      or nothing differs.
    expect: a problem that says which of these it is, and no reason on the page.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", volume, width=width)

    example = _read(tmp_path, NOTED)

    assert example.problems == [problem]
    assert "as expected" not in page.html([example])


def test_a_refusal_is_a_problem(tmp_path):
    """Checks that an example that one of the programs refuses is shown as a problem,
    and is not left out.

    ---
    given: a model that MitCAD refuses.
    expect: a problem that names MitCAD and gives its message.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0, "refused")

    assert _read(tmp_path).problems == ["MitCAD: refused"]


def test_an_example_stands_under_its_category_and_links_to_its_api(tmp_path):
    """Checks that a reader finds an example under its category and can go on from there
    to its code and the API.

    ---
    given: >-
      an example in examples/solid/ that names API-BOX, with a web address as the source
      of the files.
    expect: the heading Solid, and links to the model file and to api/box.yml there.
    """
    text = page.html([_read(tmp_path)], source="https://example.com/")

    assert "<h2>Solid</h2>" in text
    assert "<a href='https://example.com/examples/solid/cube.py'>" in text
    assert "<a href='https://example.com/api/box.yml'>Box</a>" in text


def test_only_expected_files_are_read_and_linked(tmp_path):
    """Checks that the page shows only the files that belong to an example, and no logs
    or backups that happen to be there.

    ---
    given: an example with a picture, results and a log file.
    expect: the page shows the picture and links to the results; the log is left out.
    """
    _write(tmp_path, "solidcraft", 1.0)

    example = _read(tmp_path)
    text = page.html([example])

    assert "src='solid/cube/solidcraft/picture.png'" in text
    assert "href='solid/cube/solidcraft/measurements.json'" in text
    assert "solidcraft/session.log" not in example.files
