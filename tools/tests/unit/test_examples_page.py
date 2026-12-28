"""The examples page reports what went wrong.

---
rules: [OUT-03]
"""

import json

from tools.examples import page


def _write(root, program, volume, problem=""):
    folder = root / "out" / program
    folder.mkdir(parents=True)
    solid = {"volume": volume, "minimum": [0, 0, 0], "maximum": [1, 1, 1]}
    result = {"commands": [], "solids": [solid], "problem": problem}
    (folder / "cube.json").write_text(json.dumps(result), encoding="utf-8")


def _read(root):
    (root / "examples").mkdir()
    (root / "examples" / "cube.py").write_text('"""A <cube>."""\n', encoding="utf-8")
    (example,) = page.read(root, root / "out")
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
