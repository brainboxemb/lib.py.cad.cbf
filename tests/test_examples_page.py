"""The examples page reports what went wrong."""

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
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0 + 1e-12)

    example = _read(tmp_path)

    assert example.problems == []
    assert "A &lt;cube&gt;." in page.html([example])
    assert "| A <cube>. | 1.000 mm³ | 1.000 mm³ | ok |" in page.summary([example])


def test_different_volumes_are_a_problem(tmp_path):
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.1)

    assert _read(tmp_path).problems == ["the CAD programs do not agree"]


def test_a_refusal_is_a_problem(tmp_path):
    _write(tmp_path, "solidcraft", 1.0)
    _write(tmp_path, "mitcad", 1.0, "refused")

    assert _read(tmp_path).problems == ["MitCAD: refused"]


def test_an_example_that_was_never_built_is_a_problem(tmp_path):
    assert _read(tmp_path).problems == ["not built in any CAD program"]
