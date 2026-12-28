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
    """Test: the checkout step in the job that writes output.
    Expect: no ref, so it never runs code from the pull request.
    """
    steps = WORKFLOWS["output"]["jobs"]["write"]["steps"]
    checkout = next(step for step in steps if "checkout" in step.get("uses", ""))

    assert "ref" not in checkout.get("with", {})


def test_the_jobs_that_may_write_need_no_packages():
    """Test: load the output command in a Python without installed packages (-S), as in
    the jobs that write.
    Expect: it starts and shows its help.
    """
    command = [sys.executable, "-S", "-m", "tools.output", "write", "--help"]
    done = subprocess.run(
        command, cwd=FOLDER.parents[1], capture_output=True, text=True, check=False
    )

    assert done.returncode == 0, done.stderr
