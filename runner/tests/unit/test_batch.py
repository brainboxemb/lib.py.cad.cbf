"""A batch builds many models in one session, here in a program that only pretends.

---
architecture: [ARCH-BATCH-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import pytest

from cbf import Box, ir
from cbf.backends import Backend, Command, Measurement
from cbf.errors import BackendError
from runner.batch import Job, run

SMALL, LARGE = Box(1, 1, 1).node, Box(9, 9, 9).node
REFUSED, CRASH = Box(2, 2, 2).node, Box(3, 3, 3).node


class FakeCad(Backend):
    """Keep a list of what happened. REFUSED is refused, and CRASH stops the program."""

    design_ending = ".fake"
    is_own = True

    def __init__(self, folder=None):
        self.log = []
        self.folder = folder
        self.is_running = False
        self.design = []

    def translate(self, node):
        return [Command("box", {"node": node})]

    def start(self):
        self.log.append("start")
        self.is_running = True
        self.design = []

    def stop(self):
        self.log.append("stop")
        self.is_running = False

    def clear(self):
        self._need_running()
        self.design = []

    def send(self, commands):
        self._need_running()
        node = commands[0].params["node"]
        self.log.append(f"build {node.length:g}")
        if node == REFUSED:
            self.design.append(node)
            raise BackendError("no")
        if node == CRASH:
            self.is_running = False
            raise OSError("the program is gone")
        self.design.append(node)

    def activate(self, name):
        """These models have no configurations."""

    def measure(self):
        return [Measurement(node.length, (0, 0, 0), (1, 1, 1)) for node in self.design]

    def picture(self):
        self.log.append("picture")
        return b"PNG"

    def _save(self, name):
        self.log.append(f"save {name}")
        path = self.folder / name
        path.write_text(str(self.design), encoding="utf-8")
        return path

    def _need_running(self):
        if not self.is_running:
            raise BackendError("not running")


def volumes(result):
    return [solid.volume for solid in result.solids]


def test_the_program_starts_once_and_keeps_the_order():
    """Checks the reason that the runner exists: many models in one session, each in an
    empty design.

    ---
    given: two models.
    expect: >-
      one start, both builds in the order of the jobs, one stop, and each result has
      only its own solid.
    """
    cad = FakeCad()

    results = run(cad, [Job(LARGE), Job(SMALL)])

    assert cad.log == ["start", "build 9", "build 1", "stop"]
    assert volumes(results[LARGE]) == [9]
    assert volumes(results[SMALL]) == [1]


def test_equal_models_are_built_once_with_everything_that_was_asked(tmp_path):
    """Checks that the runner does no double work when several scenarios use the same
    model, and that each still gets what it asked for.

    ---
    given: three jobs with equal models; one wants a picture and one wants a file.
    expect: one build, and one result with the picture and the file.
    """
    cad = FakeCad(tmp_path)
    equal = ir.Box(1, 1, 1)
    jobs = [Job(SMALL), Job(equal, picture=True)]

    result = run(cad, [*jobs, Job(SMALL, files=frozenset({"a.step"}))])[SMALL]

    assert cad.log == ["start", "build 1", "picture", "save a.step", "stop"]
    assert result.picture == b"PNG"
    assert set(result.files) == {"a.step"}


def test_a_refused_model_does_not_stop_the_others():
    """Checks that one wrong model does not spoil the results of the others.

    ---
    given: a model that is refused halfway, and then a good one.
    expect: >-
      the first has a problem, and nothing of it is left in the second. The program does
      not start again.
    """
    cad = FakeCad()

    results = run(cad, [Job(REFUSED), Job(SMALL)])

    assert results[REFUSED].problem == "no"
    assert volumes(results[SMALL]) == [1]
    assert cad.log.count("start") == 1


def test_the_program_starts_again_after_a_crash():
    """Checks that the models after a crash are still built, in a new session.

    ---
    given: a model that makes the program stop, and then a good one.
    expect: the crash is the problem of that model only, and there is a second start.
    """
    cad = FakeCad()

    results = run(cad, [Job(CRASH), Job(SMALL)])

    assert results[CRASH].problem == "the program is gone"
    assert results[SMALL].problem == ""
    assert cad.log == ["start", "build 3", "stop", "start", "build 1", "stop"]


def test_a_program_that_cannot_start_is_an_error():
    """Checks that a missing CAD program is reported as such, and does not look like a
    mistake in a model.

    ---
    given: a program that is not installed.
    expect: the error itself, not a problem of the first model.
    """

    class Missing(FakeCad):
        def start(self):
            raise BackendError("not installed")

    with pytest.raises(BackendError, match="not installed"):
        run(Missing(), [Job(SMALL)])
