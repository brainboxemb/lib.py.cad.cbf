"""Models are divided over sessions, and only built when CBF sends something new.

---
architecture: [ARCH-MEMORY-01, ARCH-BATCH-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import json

import pytest

from cbf import Box
from cbf.backends import Backend, Command, Measurement
from cbf.errors import BackendError
from runner.batch import Job
from runner.memory import Memory
from runner.together import run_together

BOXES = [Box(size, 1, 1).node for size in range(1, 121)]
REFUSED = Box(999, 1, 1).node


class Program:
    """A CAD program that only pretends, and writes down every box that it makes."""

    log = None
    """A file, because the sessions run in other processes."""

    def ask(self, name, document, size=0):
        if name == "box" and size == 999:
            raise BackendError("no")
        if name == "box":
            with self.log.open("a", encoding="utf-8") as file:
                file.write(f"{size:g}\n")
        return {"volume": size}

    def close(self):
        pass


class Cad(Backend):
    design_ending = ".fake"
    is_own = True
    factor = 1
    """Changes what this backend sends, as a change in CBF would."""

    def _connect(self):
        return Program()

    def translate(self, node):
        return [Command("box", {"size": node.length})]

    def start(self):
        self.session = self._connect()
        self.number = 0

    def stop(self):
        self.session.close()

    def clear(self):
        self.number += 1
        self.session.ask("new", document=self.number)

    def send(self, commands):
        size = commands[0].params["size"]
        size *= self.factor if size > 118 else 1
        self.answer = self.session.ask("box", document=self.number, size=size)

    def activate(self, name):
        """These models have no configurations."""

    def measure(self):
        return [Measurement(self.answer["volume"], (0, 0, 0), (1, 1, 1))]

    def picture(self):
        return b"PNG"

    def _save(self, name):
        raise NotImplementedError


@pytest.fixture
def built(tmp_path, monkeypatch):
    """Return a function that gives the boxes made since the last time."""
    monkeypatch.setattr(Program, "log", tmp_path / "log")

    def take():
        lines = Program.log.read_text("utf-8").split() if Program.log.exists() else []
        Program.log.unlink(missing_ok=True)
        return sorted(float(line) for line in lines)

    return take


@pytest.fixture
def memory(tmp_path):
    return Memory(tmp_path / "memory.json")


def volumes(results):
    return {model.length: result.solids[0].volume for model, result in results.items()}


def test_several_sessions_build_every_model_once(built):
    """Checks that dividing the work loses nothing and does nothing twice.

    ---
    given: 120 models, enough for three sessions.
    expect: every model is made once, and has its own result.
    """
    results = run_together(Cad, [Job(box) for box in BOXES])

    assert built() == list(range(1, 121))
    assert volumes(results) == {size: size for size in range(1, 121)}


def test_a_model_is_not_built_again_when_nothing_changed(built, memory):
    """Checks that a second run needs no CAD program, and still gives every result.

    ---
    given: the same 120 models twice, the second time only what is new.
    expect: nothing is made the second time, and the results are equal.
    """
    jobs = [Job(box) for box in BOXES]
    first = run_together(Cad, jobs, memory)
    built()

    second = run_together(Cad, jobs, memory, only_new=True)

    assert built() == []
    assert volumes(second) == volumes(first)
    assert all(result.is_remembered for result in second.values())


def test_only_models_with_other_messages_are_built(built, memory, monkeypatch):
    """Checks the promise that a pull request depends on: a model for which CBF now
    sends something else is really built, and never judged by an old answer.

    ---
    given: >-
      120 models, and then a change in the backend that makes the two largest twice as
      long. The commands stay equal; only what is sent at the last moment differs.
    expect: only those two are made, and their results are the new ones.
    """
    jobs = [Job(box) for box in BOXES]
    run_together(Cad, jobs, memory)
    built()
    monkeypatch.setattr(Cad, "factor", 2)

    results = run_together(Cad, jobs, memory, only_new=True)

    assert built() == [238, 240]
    assert volumes(results)[119] == 238
    assert volumes(results)[118] == 118


def test_a_new_model_is_built_and_then_remembered(built, memory):
    """Checks that the memory grows with what a run builds.

    ---
    given: a full run with one model, and then two runs with a second model beside it.
    expect: the first of those makes only the second model, and the other makes nothing.
    """
    run_together(Cad, [Job(BOXES[0])], memory)
    built()
    jobs = [Job(BOXES[0]), Job(BOXES[1])]

    run_together(Cad, jobs, memory, only_new=True)
    assert built() == [2]
    run_together(Cad, jobs, memory, only_new=True)
    assert built() == []


def test_a_picture_and_a_refusal_always_need_the_program(built, memory):
    """Checks that we do not use the memory for what it does not hold.

    ---
    given: a model with a picture and a model that is refused, both twice.
    expect: the second time there is a new picture, and the refusal comes again.
    """
    jobs = [Job(BOXES[0], picture=True), Job(REFUSED)]
    run_together(Cad, jobs, memory)
    built()

    results = run_together(Cad, jobs, memory, only_new=True)

    assert built() == [1]
    assert results[BOXES[0]].picture == b"PNG"
    assert results[REFUSED].problem == "no"
    assert not any(result.is_remembered for result in results.values())


def test_a_full_run_builds_everything_and_starts_the_memory_again(
    built, memory, tmp_path
):
    """Checks that a full run does not trust the memory, and that models which no longer
    exist do not stay in it.

    ---
    given: a full run with two models, and then a full run with one of them.
    expect: that one is made again, and the memory is as large as after that one alone.
    """
    run_together(Cad, [Job(box) for box in BOXES[:2]], memory)
    built()

    run_together(Cad, [Job(BOXES[0])], memory)

    assert built() == [1]
    kept = json.loads((tmp_path / "memory.json").read_text("utf-8"))
    assert len(kept) == 2  # The start of the program, and one model.
