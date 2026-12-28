"""The examples page groups the examples and reports what went wrong.

---
rules: [OUT-03]
architecture: [ARCH-TRACE-01]
"""

import json

from tools.areas import Area
from tools.gallery import page
from tools.gallery.read import read

CUBE = '''"""A <cube>.

---
api: [API-BOX]
"""
'''
BOX = "{id: API-BOX, name: Box, summary: A box., rules: [BOX-01]}"


def _write(root, program, volume, problem=""):
    folder = root / "out" / program / "solid"
    folder.mkdir(parents=True)
    solid = {"volume": volume, "minimum": [0, 0, 0], "maximum": [1, 1, 1]}
    result = {"commands": [], "solids": [solid], "problem": problem}
    (folder / "cube.json").write_text(json.dumps(result), encoding="utf-8")


def _read(root):
    for name, text in {"examples/solid/cube.py": CUBE, "api/box.yml": BOX}.items():
        (root / name).parent.mkdir(parents=True)
        (root / name).write_text(text, encoding="utf-8")
    area = Area("library", root, root, code=())
    (example,) = read(area, root / "out")
    return example


def test_equal_results_give_no_problem(tmp_path):
    """Test: two volumes that differ by a rounding error, and a title with < and >.
    Expect: no problem, and the title is safe to show in HTML.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0 + 1e-12)

    example = _read(tmp_path)

    assert example.problems == []
    assert "A &lt;cube&gt;." in page.html([example])


def test_different_volumes_are_a_problem(tmp_path):
    """Test: a volume of 1.0 in one CAD program and 1.1 in the other.
    Expect: a problem that says that the programs do not agree.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.1)

    assert _read(tmp_path).problems == ["the CAD programs do not agree"]


def test_a_refusal_is_a_problem(tmp_path):
    """Test: a model that MitCAD refuses.
    Expect: a problem that names MitCAD and gives its message.
    """
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0, "refused")

    assert _read(tmp_path).problems == ["MitCAD: refused"]


def test_an_example_stands_under_its_category_and_links_to_its_api(tmp_path):
    """Test: an example in examples/solid/ that names API-BOX, with a web address as
    the source of the files.
    Expect: the heading Solid, and links to the model file and to api/box.yml there.
    """
    text = page.html([_read(tmp_path)], source="https://example.com/")

    assert "<h2>Solid</h2>" in text
    assert "<a href='https://example.com/examples/solid/cube.py'>" in text
    assert "<a href='https://example.com/api/box.yml'>Box</a>" in text
