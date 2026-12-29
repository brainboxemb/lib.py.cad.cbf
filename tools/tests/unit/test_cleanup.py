"""Only branches whose work is done are removed.

---
architecture: [ARCH-CLEAN-01]
"""

import pytest

from tools.cleanup.rules import Pull, Repository, clean, finished, unclear


def pull(number, head, **other):
    known = {
        "open": False,
        "merged": True,
        "commit": "last",
        "base": "main",
        "own": True,
    }
    return Pull(number=number, head=head, **(known | other))


def repository(names, *pulls):
    return Repository("main", {name: "last" for name in names}, list(pulls))


def test_a_merged_branch_and_old_output_go():
    """Checks the two kinds of branches that have no more use.

    ---
    given: a merged branch, and the output of a pull request that was closed unmerged.
    expect: both go, each with its pull request.
    """
    known = repository(
        ["7-ring", "build/pr-8"], pull(7, "7-ring"), pull(8, "x", merged=False)
    )

    assert {name: done.number for name, done in finished(known).items()} == {
        "7-ring": 7,
        "build/pr-8": 8,
    }


@pytest.mark.parametrize(
    "other",
    [{"commit": "earlier"}, {"merged": False}, {"base": "6-knob"}, {"own": False}],
    ids=["new work", "not merged", "merged elsewhere", "branch of somebody else"],
)
def test_a_branch_stays_when_its_work_may_not_be_on_main(other):
    """Checks that no work is lost, because a removed branch is hard to get back.

    ---
    given: a closed pull request that differs in one way from a normal merged one.
    expect: its branch stays, and is named as one that a person must judge.
    """
    known = repository(["7-ring"], pull(7, "7-ring", **other))

    assert finished(known) == {}
    assert unclear(known) == ["7-ring"]


@pytest.mark.parametrize("name", ["main", "gh-pages", "build/main", "build/other"])
def test_a_permanent_branch_always_stays(name):
    """Checks that a branch that we always need stays, whatever a pull request says.

    ---
    given: a merged pull request that came from that branch.
    expect: it stays, and nobody has to judge it.
    """
    known = repository([name], pull(7, name))

    assert finished(known) == {}
    assert unclear(known) == []


@pytest.mark.parametrize("use", [{"head": "7-ring"}, {"head": "8", "base": "7-ring"}])
def test_a_branch_of_an_open_pull_request_stays(use):
    """Checks that an open pull request keeps the branches that it needs.

    ---
    given: a merged branch that an open pull request also comes from, or goes to.
    expect: it stays.
    """
    known = repository(
        ["7-ring"], pull(7, "7-ring"), pull(8, open=True, merged=False, **use)
    )

    assert finished(known) == {}


def test_output_of_an_open_pull_request_stays():
    """Checks that output can be read as long as its pull request is open.

    ---
    given: the output of an open pull request.
    expect: it stays.
    """
    known = repository(["build/pr-8"], pull(8, "x", open=True, merged=False))

    assert finished(known) == {}


def test_without_remove_the_report_only_says_what_would_go():
    """Checks the list that you see before you really remove branches.

    ---
    given: one finished branch and one without a pull request.
    expect: the first would go, and the second is yours to judge.
    """
    known = repository(["7-ring", "try"], pull(7, "7-ring"))

    text, well = clean(known, None, None)

    assert well
    assert "Would remove these branches: 1\n\n- `7-ring`, merged in #7" in text
    assert "Look at these yourself: 1\n\n- `try`" in text


def test_a_closed_pull_request_removes_only_its_own_branches():
    """Checks that closing one pull request does not clean up everything else.

    ---
    given: two merged pull requests, one with output; clean up for that one.
    expect: only its branch and its output go.
    """
    known = repository(
        ["7-ring", "build/pr-7", "8-knob"], pull(7, "7-ring"), pull(8, "8-knob")
    )
    removed = []

    clean(known, 7, lambda name, commit: removed.append((name, commit)))

    assert removed == [("7-ring", "last"), ("build/pr-7", "last")]


def test_one_failure_does_not_stop_the_others():
    """Checks that a branch that cannot be removed is reported, and the rest still goes.

    ---
    given: two finished branches, of which GitHub refuses the first.
    expect: the second is removed, and the report names the first with the reason.
    """

    def remove(name, commit):
        if name == "7-ring":
            raise RuntimeError("refused")

    known = repository(["7-ring", "8-knob"], pull(7, "7-ring"), pull(8, "8-knob"))

    text, well = clean(known, None, remove)

    assert not well
    assert "Removed branches: 1\n\n- `8-knob`" in text
    assert "Not removed: 1\n\n- `7-ring`: refused" in text
