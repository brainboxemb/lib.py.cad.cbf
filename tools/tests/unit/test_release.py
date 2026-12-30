"""The release takes the newest version and its text from the changelog.

---
architecture: [ARCH-RELEASE-01]
"""

import pytest

from tools.areas import ROOT
from tools.release import __main__ as release
from tools.release.changelog import Version, newest

START = "# Changelog\n\n## Unreleased\n\nNothing yet.\n"
TWO = f"{START}\n## 0.2.0 - 2027-01-05\n\nNew.\n\n### Solids\n\n- One.\n"
TWO += "\n## 0.1.0 - 2026-12-30\n\nOld.\n"


def test_the_newest_version_has_only_its_own_text():
    """Reads a changelog with two versions.

    ---
    given: Unreleased, 0.2.0 and 0.1.0.
    expect: 0.2.0, with its subjects and without the text of the others.
    """
    assert newest(TWO) == Version("0.2.0", "New.\n\n### Solids\n\n- One.")


def test_without_a_version_there_is_nothing_to_release():
    """Reads a changelog that has only new work.

    ---
    given: only Unreleased.
    expect: no version, and no error.
    """
    assert newest(START) is None


@pytest.mark.parametrize("title", ["0.2.0", "v0.2.0 - 2027-01-05", "0.2 - 2027-01-05"])
def test_a_wrong_title_is_an_error(title):
    """Reads a version that is written in another way.

    ---
    given: a title without a date, with a v, or with two numbers.
    expect: an error with that title, and no silent skip of the release.
    """
    with pytest.raises(ValueError, match=title):
        newest(f"{START}\n## {title}\n\nNew.\n")


def test_our_changelog_can_be_read():
    """Reads the real changelog, so that a mistake shows in the pull request.

    ---
    given: CHANGELOG.md.
    expect: a version with a text.
    """
    version = newest((ROOT / "CHANGELOG.md").read_text("utf-8"))

    assert version and version.notes


@pytest.mark.parametrize(
    ("tags", "arguments", "released"),
    [("", ["--publish"], True), ("", [], False), ("abc v", ["--publish"], False)],
)
def test_it_releases_only_a_new_version_and_only_when_asked(
    monkeypatch, tags, arguments, released
):
    """Runs the command with pretended answers of Git and GitHub.

    ---
    given: a version with or without a tag, with and without --publish.
    expect: a release of this commit, only for a new version with --publish.
    """
    calls = []

    def run(*command, text=None):
        calls.append(command)
        return {"ls-remote": tags, "rev-parse": "c0ff"}.get(command[1], "")

    monkeypatch.setattr(release, "run", run)

    assert release.main(arguments) == 0
    made = [command for command in calls if command[0] == "gh"]
    assert len(made) == released
    assert all("--target=c0ff" in command for command in made)
