"""Build many models in one session of a CAD program.

First collect the jobs, then run them. Starting a program takes longer than building a
small model, so the program starts once and every model gets an empty design.

This is all that a batch does. `runner/together.py` runs several at the same time.

---
architecture: [ARCH-BATCH-01]
"""

import contextlib
import tempfile
import time
import warnings
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from warnings import WarningMessage

from cbf import ir
from cbf.backends.base import Backend, Measurement
from cbf.forge import Forge


@dataclass(frozen=True)
class Job:
    """One model, and what we want to know of it. It is always measured."""

    model: ir.Node
    picture: bool = False
    files: frozenset[str] = frozenset()
    """Names of files to save, such as plate.step."""


@dataclass
class Result:
    """What a CAD program made of one model."""

    solids: list[Measurement] = field(default_factory=list)
    picture: bytes = b""
    files: dict[str, bytes] = field(default_factory=dict)
    warnings: list[WarningMessage] = field(default_factory=list)
    problem: str = ""
    """Why it failed. What was made before that is still there."""
    seconds: float = 0
    """How long it took to build and measure."""
    is_remembered: bool = False
    """Whether the answers came from memory, and not from the program."""


def run(backend: Backend, jobs: Iterable[Job]) -> dict[ir.Node, Result]:
    """Run the jobs in order and return the result of every model.

    Equal models are built once. A model that fails does not stop the others.
    """
    return {job.model: result for job, result in run_each(backend, merge(jobs))}


def run_each(backend: Backend, jobs: Iterable[Job]) -> Iterator[tuple[Job, Result]]:
    """Start the program, and take, build and return one job after the other."""
    with Forge(backend) as forge:
        for job in jobs:
            result = Result()
            started = time.perf_counter()
            try:
                build(forge, job, result)
            except Exception as error:  # A program can fail in any way; go on.
                result.problem = str(error) or type(error).__name__
                _recover(backend)
            result.seconds = time.perf_counter() - started
            yield job, result


def merge(jobs: Iterable[Job]) -> list[Job]:
    """Make one job of all jobs with the same model."""
    merged: dict[ir.Node, Job] = {}
    for job in jobs:
        known = merged.get(job.model, job)
        picture = known.picture or job.picture
        merged[job.model] = Job(known.model, picture, known.files | job.files)
    return list(merged.values())


def build(forge: Forge, job: Job, result: Result) -> None:
    """Build one model, and add to the result what we want to know of it."""
    with warnings.catch_warnings(record=True) as result.warnings:
        warnings.simplefilter("always")
        forge.build(job.model)
    result.solids = forge.measure()
    if job.picture:
        result.picture = forge.picture()
    with tempfile.TemporaryDirectory(prefix="cbf-runner-") as folder:
        for name in sorted(job.files):
            path = Path(folder, name)
            forge.save(path)
            result.files[name] = path.read_bytes()


def _recover(backend: Backend) -> None:
    """Start the program again when it does not answer after a failure."""
    try:
        backend.clear()
    except Exception:  # It may have crashed, so nothing it says is certain.
        with contextlib.suppress(Exception):
            backend.stop()
        backend.start()
