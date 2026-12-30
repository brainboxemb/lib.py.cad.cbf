"""A list of the files of a model agrees with what a run reads.

---
api: [API-LIST-FILES, API-LISTED-FILE, API-LISTED-IMPORT]
architecture: [ARCH-IMPORT-01]
"""

from pathlib import Path

import pytest

from cbf.forge import Forge
from cbf.forge.listing import list_files
from cbf.forge.loader import load

EXAMPLES = sorted((Path(__file__).parents[2] / "examples").rglob("*.py"))


def test_a_list_uses_text_that_is_not_saved_too(tmp_path):
    """Checks that an editor sees the files of the text on the screen, and not of the
    text that was saved.

    ---
    given: a saved file without imports, and an editor in which it has one.
    expect: both files.
    architecture: [ARCH-IMPORT-01]
    """
    plate, sizes = tmp_path / "plate.py", tmp_path / "sizes.py"
    plate.write_text("")
    sizes.write_text("width = 10")
    screen = {plate.resolve(): b"import sizes"}

    files = list_files(plate, read=lambda path: screen.get(path) or path.read_bytes())

    assert [file.path.name for file in files] == ["plate.py", "sizes.py"]


def test_a_list_of_a_file_that_is_not_there_says_so(tmp_path):
    """Checks that a model that somebody just removed gives a message, and no error.

    ---
    given: list the files of a model that is not there.
    expect: only that file, with the reason.
    """
    [file] = Forge().list_files(tmp_path / "away.py")

    assert file.problem.startswith("Cannot read")


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.stem)
def test_a_list_has_every_file_that_a_run_reads(path):
    """Checks that a list and a run agree about the real examples, also those with many
    imports.

    ---
    given: load every example and remember what it reads, and list its files.
    expect: the same files, and no mistakes.
    architecture: [ARCH-IMPORT-01]
    """
    read = set()

    def remember(file):
        read.add(file.resolve())
        return file.read_bytes()

    load(path, read=remember)
    files = Forge().list_files(path)

    assert {file.path for file in files} == read
    assert not any(one.problem for file in files for one in (file, *file.imports))
