"""The workflows keep the promises of the architecture.

---
architecture: [ARCH-OUT-01, ARCH-CLEAN-01, ARCH-RELEASE-01]
"""

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

FOLDER = Path(__file__).parents[3] / ".github" / "workflows"
WORKFLOWS = {
    path.stem: yaml.load(path.read_text("utf-8"), yaml.BaseLoader)
    for path in FOLDER.glob("*.yml")
}


@pytest.mark.parametrize("name", ["output", "publish"])
def test_output_is_only_made_and_published_by_hand(name):
    """Checks that a push or a pull request never makes or publishes output by itself.

    ---
    given: what starts the Output and Publish workflows.
    expect: only a person who starts them by hand.
    """
    assert list(WORKFLOWS[name]["on"]) == ["workflow_dispatch"]


def test_only_these_jobs_may_write():
    """Checks that no other job on GitHub gets the right to change the repository
    without us noticing it.

    ---
    given: the permissions of every workflow and job.
    expect: >-
      only the jobs that write output, publish, remove branches and release may write;
      all else only reads.
    """
    writers = [
        f"{name}/{job}"
        for name, workflow in sorted(WORKFLOWS.items())
        for job, details in workflow["jobs"].items()
        if "write" in details.get("permissions", {}).values()
    ]

    assert writers == [
        "cleanup/clean",
        "output/write",
        "publish/publish",
        "release/release",
    ]
    for workflow in WORKFLOWS.values():
        assert workflow["permissions"] == {"contents": "read"}


def test_a_job_that_may_write_does_not_run_code_of_a_pull_request():
    """Checks that the job that writes output reads the files of a pull request, but
    runs only our own code.

    ---
    given: the steps of the job that writes output.
    expect: >-
      the pull request goes to the folder source, without a password, and every command
      runs the tools of the branch that the workflow started from.
    notes: >-
      Everyone can open a pull request. Its code would otherwise run with the right to
      change this repository.
    """
    steps = WORKFLOWS["output"]["jobs"]["write"]["steps"]
    checkouts = [
        step.get("with", {}) for step in steps if "checkout" in step.get("uses", "")
    ]
    own, pull_request = checkouts
    commands = [step["run"] for step in steps if "run" in step]

    assert own == {}
    assert pull_request["path"] == "source"
    assert pull_request["persist-credentials"] == "false"
    assert all("python -m tools.output " in command for command in commands)
    assert not any("working-directory" in step for step in steps)


def test_cleanup_runs_only_the_code_of_main():
    """Checks that a pull request cannot change which branches are removed when it
    closes.

    ---
    given: the only checkout in the Cleanup workflow.
    expect: main of CBF, also when another repository calls the workflow.
    """
    steps = WORKFLOWS["cleanup"]["jobs"]["clean"]["steps"]
    checkouts = [step["with"] for step in steps if "uses" in step]

    assert checkouts == [{"repository": "brainboxemb/lib.py.cad.cbf", "ref": "main"}]


def test_cleanup_by_hand_only_shows_unless_you_choose_delete():
    """Checks that starting Cleanup by hand removes nothing by itself.

    ---
    given: the choice delete, by hand and when another repository calls the workflow.
    expect: it is off.
    """
    for start in ("workflow_dispatch", "workflow_call"):
        choice = WORKFLOWS["cleanup"]["on"][start]["inputs"]["delete"]
        assert choice["default"] == "false"


def test_a_release_waits_for_the_checks_of_main():
    """Checks that nothing is released from a pull request or from a commit that failed.

    ---
    given: what starts the Release workflow, and which commit it takes.
    expect: only Library that ended well after a merge, and the commit that it checked.
    """
    workflow = WORKFLOWS["release"]
    job = workflow["jobs"]["release"]
    run = "github.event.workflow_run"

    assert list(workflow["on"]) == ["workflow_run"]
    assert workflow["on"]["workflow_run"]["workflows"] == ["Library"]
    assert workflow["on"]["workflow_run"]["branches"] == ["main"]
    assert f"{run}.conclusion == 'success' && {run}.event == 'push'" == job["if"]
    assert job["steps"][0]["with"] == {"ref": f"${{{{ {run}.head_sha }}}}"}


@pytest.mark.parametrize(
    "command", [["tools.output", "write"], ["tools.release"]], ids=["output", "release"]
)
def test_writing_and_publishing_need_no_packages(command):
    """Checks that the commands to write and publish work with only Python itself.

    ---
    given: >-
      load the output and release commands in a Python without installed packages (-S),
      as on GitHub.
    expect: it starts and shows its help.
    notes: >-
      The jobs that may write install nothing. They stopped once, because reading the
      examples needs PyYAML.
    """
    command = [sys.executable, "-S", "-m", *command, "--help"]
    done = subprocess.run(
        command, cwd=FOLDER.parents[1], capture_output=True, text=True, check=False
    )

    assert done.returncode == 0, done.stderr
