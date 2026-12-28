"""The workflows keep the promises of the architecture.

---
architecture: [ARCH-OUT-01]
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
    """Test: what starts the Output and Publish workflows.
    Expect: only a person who starts them by hand.
    """
    assert list(WORKFLOWS[name]["on"]) == ["workflow_dispatch"]


def test_only_these_jobs_may_write():
    """Test: the permissions of every workflow and job.
    Expect: only the jobs that write output and publish may write; all else only reads.
    """
    writers = [
        f"{name}/{job}"
        for name, workflow in sorted(WORKFLOWS.items())
        for job, details in workflow["jobs"].items()
        if "write" in details.get("permissions", {}).values()
    ]

    assert writers == ["output/write", "publish/publish"]
    for workflow in WORKFLOWS.values():
        assert workflow["permissions"] == {"contents": "read"}


def test_a_job_that_may_write_does_not_run_code_of_a_pull_request():
    """Test: the steps of the job that writes output.
    Expect: the pull request goes to the folder source, without a password, and every
    command runs the tools of the branch that the workflow started from.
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


def test_writing_and_publishing_need_no_packages():
    """Test: load the output command in a Python without installed packages (-S), as on
    GitHub.
    Expect: it starts and shows its help.
    """
    command = [sys.executable, "-S", "-m", "tools.output", "write", "--help"]
    done = subprocess.run(
        command, cwd=FOLDER.parents[1], capture_output=True, text=True, check=False
    )

    assert done.returncode == 0, done.stderr
