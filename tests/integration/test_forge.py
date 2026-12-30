"""Forge and the command line drive a backend in the right order, here a stub.

---
api: [API-FORGE, API-BUILD, API-MEASURE, API-LOAD-MODEL, API-SAVE]
architecture: [ARCH-MODEL-01]
complexity: high
reason: A list of separate tests, each easy to follow, with one stub for all of them.
"""

import random
import sys
from pathlib import Path

import pytest

from cbf import __main__ as command_line
from cbf import ir
from cbf.backends import Backend, Command, Measurement
from cbf.errors import BackendError, NotSupportedError
from cbf.forge import Forge
from cbf.forge.loader import load

PLATE = Path(__file__).parents[2] / "examples" / "solid" / "operations" / "plate.py"
SOLID = Measurement(1.0, (0, 0, 0), (1, 1, 1))


class StubBackend(Backend):
    """Remember what was asked, measure one solid and save a file."""

    design_ending = ".stub"
    folder = Path()
    is_own = True

    def __init__(self, units="mm"):
        super().__init__(units)
        self.calls = []

    def translate(self, node):
        self.calls.append("translate")
        if node == ir.Box(1, 1, 1):
            raise BackendError("no boxes today")
        return [Command("box", {})]

    def start(self):
        self.calls.append("start")

    def stop(self):
        self.calls.append("stop")

    def clear(self):
        self.calls.append("clear")

    def send(self, commands):
        self.calls.append(f"send {len(commands)}")

    def activate(self, name):
        self.calls.append(f"activate {name}")

    def measure(self):
        self.calls.append("measure")
        return [SOLID]

    def picture(self):
        return b""

    def _save(self, name):
        path = self.folder / name
        path.write_text("design", encoding="utf-8")
        return path


def test_forge_starts_builds_and_stops():
    """Checks that Forge uses a backend in the right order, and stops the CAD program at
    the end.

    ---
    given: load, build and measure the plate in a with-block.
    expect: start, translate, send, measure and stop, each once and in that order.
    """
    backend = StubBackend()
    forge = Forge(backend)
    model = forge.load_model(PLATE)

    with forge:
        forge.build(model)
        assert forge.measure() == [SOLID]

    assert backend.calls == ["start", "translate", "clear", "send 1", "measure", "stop"]


def test_a_saved_file_goes_to_a_new_folder_and_replaces_an_old_file(tmp_path):
    """Checks that saving works in a folder that is not there yet, and also when the
    file exists from an earlier run.

    ---
    given: save a design twice in a folder that does not exist yet.
    expect: the file is there, and nothing is left where the program made it.
    """
    backend = StubBackend()
    backend.folder = tmp_path

    for _ in range(2):
        Forge(backend).save(tmp_path / "new" / "plate.stub")

    assert (tmp_path / "new" / "plate.stub").read_text("utf-8") == "design"
    assert not (tmp_path / "plate.stub").exists()


def test_a_file_of_another_kind_is_refused():
    """Checks that a file name with an ending that the program cannot write is refused
    before anything is saved.

    ---
    given: save a drawing.
    expect: an error that names the endings that do work.
    """
    with pytest.raises(NotSupportedError, match="saves .stub or .step, not 'a.dxf'"):
        Forge(StubBackend()).save("a.dxf")


def test_nothing_is_sent_when_the_model_cannot_be_translated():
    """Checks that a model that cannot be built does not leave half a design in the CAD
    program, and that the program still stops.

    ---
    given: build a model that the backend refuses to translate.
    expect: the error reaches the user, nothing is sent, and the backend still stops.
    """
    backend = StubBackend()

    with pytest.raises(BackendError, match="no boxes"), Forge(backend) as forge:
        forge.build(ir.Box(1, 1, 1))

    assert backend.calls == ["start", "translate", "stop"]


def test_building_without_a_backend_is_refused():
    """Checks that Forge can exist without a backend, to load models only, and says what
    is missing when you do build.

    ---
    given: build with a Forge that has no backend.
    expect: an error that asks to choose one.
    """
    with pytest.raises(BackendError, match="Choose a backend"):
        Forge().build(ir.Box(1, 1, 1))


@pytest.fixture
def run(monkeypatch):
    def start(*arguments):
        monkeypatch.setattr("sys.argv", ["cbf", *map(str, arguments)])
        return command_line.main()

    monkeypatch.setitem(command_line.BACKENDS, "solidcraft", StubBackend)
    return start


def test_the_command_line_shows_the_model_without_a_backend(run, capsys):
    """Checks that you can look at a model without a CAD program.

    ---
    given: run the command line on the plate without --backend.
    expect: it prints the model tree and ends with code 0.
    """
    assert run(PLATE) == 0
    assert capsys.readouterr().out.startswith("Cut(")


def test_the_command_line_measures_with_a_backend(run, capsys):
    """Checks that the command line builds the model and shows what the CAD program
    measured.

    ---
    given: run the command line on the plate with --backend.
    expect: it prints the measured solid and ends with code 0.
    """
    assert run(PLATE, "--backend", "solidcraft") == 0
    assert capsys.readouterr().out == f"{SOLID}\n"


def test_the_command_line_reports_a_mistake_in_one_line(run, capsys, tmp_path):
    """Checks that a mistake in a model gives a readable message, and not the whole
    error trace of Python.

    ---
    given: run the command line on a file where model is the number 5.
    expect: one line that names the file and the mistake, and code 1.
    """
    path = tmp_path / "wrong.py"
    path.write_text("model = 5", encoding="utf-8")

    assert run(path) == 1
    assert capsys.readouterr().err == (
        "wrong.py: `model` must be a solid or a component, not int.\n"
    )


def test_the_command_line_takes_a_model_path(run, capsys, tmp_path):
    """Checks that a model can import from a folder that the command line names, and
    that a wrong folder gives a readable message.

    ---
    given: >-
      a model that imports a file from another folder, and a folder that is not there.
    expect: the model tree the first time, and then a message with the folder.
    architecture: [ARCH-IMPORT-01]
    """
    plate, parts = tmp_path / "plate.py", tmp_path / "parts"
    plate.write_text("import knob\nmodel = knob.model")
    parts.mkdir()
    (parts / "knob.py").write_text("from cbf import Box\nmodel = Box(1, 2, 3)")

    assert run(plate, "--model-path", parts) == 0
    assert "Box" in capsys.readouterr().out
    assert run(plate, "--model-path", tmp_path / "nowhere") == 1
    assert "nowhere is not a folder" in capsys.readouterr().err


def test_an_editor_gives_text_that_is_not_saved(tmp_path):
    """Checks that an editor can load a model with the text on the screen, also for a
    file that the model imports.

    ---
    given: two saved files, and an editor in which the imported one has another size.
    expect: the size of the editor.
    architecture: [ARCH-IMPORT-01]
    """
    plate, sizes = tmp_path / "plate.py", tmp_path / "sizes.py"
    plate.write_text(
        "import sizes\nfrom cbf import Box\nmodel = Box(sizes.width, 1, 1)"
    )
    sizes.write_text("width = 10")
    screen = {sizes: b"width = 30"}

    model = load(plate, read=lambda path: screen.get(path) or path.read_bytes())

    assert model.length == 30


def test_an_import_leaves_the_rest_of_python_alone(tmp_path):
    """Checks that a model file with the name of a Python module is only used by models.

    ---
    given: a model that imports its own random.py, and Python itself with random.
    expect: the model has its own file, and Python still has the usual module.
    architecture: [ARCH-IMPORT-01]
    """
    plate = tmp_path / "plate.py"
    plate.write_text(
        "import random\nfrom cbf import Box\nmodel = Box(random.width, 1, 1)"
    )
    (tmp_path / "random.py").write_text("width = 30")

    model = Forge().load_model(plate)

    assert model.length == 30
    assert sys.modules["random"] is random


SIZES = """
from cbf import Configuration, Configurations, Cylinder, Parameter
size = Parameter(8)
model = Configurations(
    Cylinder(d=size, h=5), Configuration("A", size=6), Configuration("B")
)
"""


def test_every_configuration_is_also_built_as_a_model_of_its_own(tmp_path):
    """Checks that CBF compares what the program makes of a configuration with the model
    itself, and that the design is on the active one when it is ready.

    ---
    given: build a model with the configurations A, which is active, and B.
    expect: B is built and measured alone, and measured again in the design.
    rules: [CONFIGURATION-01, CONFIGURATION-03]
    """
    backend = StubBackend()
    path = tmp_path / "sizes.py"
    path.write_text(SIZES, encoding="utf-8")

    forge = Forge(backend)
    forge.build(forge.load_model(path))

    alone = ["translate", "clear", "translate", "send 1", "measure"]
    design = ["clear", "send 1", "activate B", "measure", "activate A"]
    assert backend.calls == alone + design


def test_a_program_that_is_open_gets_no_other_designs(tmp_path):
    """Checks that CBF makes only the design itself in a program that somebody uses.

    ---
    given: build a model with two configurations in a program that is not ours.
    expect: only one design, in which each configuration was chosen once.
    rules: [CONFIGURATION-03, OPEN-01]
    """
    backend = StubBackend()
    backend.is_own = False
    path = tmp_path / "sizes.py"
    path.write_text(SIZES, encoding="utf-8")

    forge = Forge(backend)
    forge.build(forge.load_model(path))

    assert backend.calls == ["translate", "clear", "send 1", "activate B", "activate A"]
