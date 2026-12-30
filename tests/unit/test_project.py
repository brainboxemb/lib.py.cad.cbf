"""CBF reads `proj.yml` itself. It must read the same as every other program with YAML.

---
architecture: [ARCH-IMPORT-01]
"""

import pytest
import yaml

from cbf import InvalidModelError
from cbf.forge.project import read_import_paths

GOOD = [
    "import_paths:\n  - ../a\n  - ../b\n",
    "import_paths:\n- .\n- ..\n",
    "# why\n\nimport_paths: # here\n  # first\n  - ../a # one\n\n  - 'it''s # b'\n",
    'import_paths:\n  - "D:\\\\my models"\n  - D:\\my models\n  - a#b, c\n',
    "import_paths: [../a, 'b, c', \"d\"] # all\n",
    "import_paths: [ ../my models , -x, ]\n",
    "import_paths: []\n",
    "import_paths:\r\n  - ../a\r\n",
]


@pytest.mark.parametrize("text", GOOD)
def test_the_folders_are_the_same_as_in_yaml(text):
    """Checks lists in the ways that people write them, with comments and quotes.

    ---
    given: a list with a line for each folder, or between brackets.
    expect: the same folders as the YAML library gives.
    """
    assert read_import_paths(text) == yaml.safe_load(text)["import_paths"]


@pytest.mark.parametrize("text", ["", "# later\n", "import_paths:\n"])
def test_a_file_without_folders_is_fine(text):
    """Checks that someone can empty the list or start with only a comment.

    ---
    given: a file without any folder.
    expect: no folders, and no error.
    """
    assert read_import_paths(text) == []


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ("schema: 1\nimport_paths: []\n", 1),
        ("import_paths: ../a\n", 1),
        ("import_paths: [../a\n", 1),
        ("import_paths: [../a, [b]]\n", 1),
        ("import_paths: [a]\nimport_paths: [b]\n", 2),
        ("import_paths: [a]\n  - b\n", 2),
        ("import_paths:\n  - ../a\n  - b: c\n", 3),
        ("import_paths:\n  - 'a\n", 2),
        ("import_paths:\n  - *a\n", 2),
        ("- ../a\n", 1),
    ],
)
def test_the_rest_of_yaml_is_refused(text, line):
    """Checks that what CBF cannot read gives an error with its line. Reading it wrong
    would import another file than the user means.

    ---
    given: other names, other values, and lists that do not end.
    expect: an error that names the line.
    """
    with pytest.raises(InvalidModelError, match=f"proj.yml, line {line}: only"):
        read_import_paths(text)
