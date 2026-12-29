"""Build a list of models in several sessions at the same time, and only what is new.

---
architecture: [ARCH-MEMORY-01, ARCH-BATCH-01]
"""

import time
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import Value
from typing import Any

from cbf import ir
from cbf.backends import Backend
from cbf.errors import CbfError
from cbf.forge import Forge
from runner.batch import Job, Result, build, merge, run_each
from runner.memory import (
    START,
    Calls,
    Memory,
    OtherMessage,
    Player,
    Recorder,
    key_of,
    with_session,
)

SESSIONS = 3
"""A machine of GitHub has four processors, and our own program needs one."""
_WORTH_A_SESSION = 50
"""On GitHub, starting MitCAD takes as long as building about this many models."""

_next: Any = None
"""The number of the next job, shared by all processes."""


def run_together(
    program: type[Backend],
    jobs: Iterable[Job],
    memory: Memory | None = None,
    only_new: bool = False,
) -> dict[ir.Node, Result]:
    """Return the result of every model, like `run` does.

    With `only_new`, a model for which CBF sends what the memory knows is not built. All
    that is built goes into the memory.
    """
    jobs = merge(jobs)
    results = _remembered(program, jobs, memory) if memory and only_new else {}
    left = [job for job in jobs if job.model not in results]
    if memory and not only_new:
        memory.forget()
    if left:
        for number, result, calls in _build(program, left):
            results[left[number].model] = result
            if memory:
                memory.add(calls)
    if memory:
        memory.save()
    return results


def _remembered(
    program: type[Backend], jobs: list[Job], memory: Memory
) -> dict[ir.Node, Result]:
    """Return the results of the models for which CBF sends nothing new."""
    start = memory.find(START)
    if start is None:
        return {}
    player = Player(start)
    backend = with_session(program, lambda connect: player)()
    results = {}
    try:
        with Forge(backend) as forge:
            for job in jobs:
                result = _from_memory(forge, backend, player, job, memory)
                if result:
                    results[job.model] = result
    except OtherMessage:  # Already at the start, so nothing is known.
        return {}
    return results


def _from_memory(
    forge: Forge, backend: Backend, player: Player, job: Job, memory: Memory
) -> Result | None:
    """A picture or a file is no message, so for those the program is always needed."""
    if job.picture or job.files:
        return None
    result = Result(is_remembered=True)
    started = time.perf_counter()
    try:
        calls = memory.find(key_of(backend, job.model))
        if calls is None:
            return None
        player.play(calls)
        build(forge, job, result)
    except (CbfError, OtherMessage):
        return None
    result.seconds = time.perf_counter() - started
    return result if player.is_done else None


Built = tuple[int, Result, dict[str, Calls]]


def _build(program: type[Backend], jobs: list[Job]) -> list[Built]:
    sessions = min(SESSIONS, 1 + len(jobs) // _WORTH_A_SESSION)
    first = Value("i", 0)
    if sessions == 1:
        _share(first)
        return _work(program, jobs)
    with ProcessPoolExecutor(sessions, initializer=_share, initargs=(first,)) as pool:
        work = [pool.submit(_work, program, jobs) for _ in range(sessions)]
        return [built for session in work for built in session.result()]


def _share(first: Any) -> None:
    global _next
    _next = first


def _work(program: type[Backend], jobs: list[Job]) -> list[Built]:
    """Build in one session until none are left; every session takes the next job."""
    built: list[Built] = []
    taken: list[int] = []
    start: dict[str, Calls] = {}
    backend = with_session(program, lambda connect: Recorder(connect()))()

    def take() -> Iterable[Job]:
        start[START] = backend.heard.take()
        while (number := _take_number()) < len(jobs):
            taken.append(number)
            yield jobs[number]

    for job, result in run_each(backend, take()):
        calls = backend.heard.take()
        is_known = calls and not (result.problem or job.picture or job.files)
        kept = {key_of(backend, job.model): calls} if is_known else {}
        built.append((taken[-1], result, kept))
    if built:
        built[0][2].update(start)
    return built


def _take_number() -> int:
    with _next.get_lock():
        _next.value += 1
        return _next.value - 1
