"""The layer around a model: load it, and build it with a backend.

---
architecture: [ARCH-MODEL-01]
"""

from collections.abc import Iterable
from pathlib import Path
from typing import Self

from cbf import ir
from cbf.backends.base import Backend, Measurement
from cbf.errors import BackendError, CbfError
from cbf.forge.listing import ListedFile, list_files
from cbf.forge.loader import load


class Forge:
    """Load models and build them with one configured backend.

        forge = Forge(SolidCraft())
        model = forge.load_model("plate.py")
        with forge:
            forge.build(model)
            print(forge.measure())

    Loading needs no backend. The with block starts and stops the CAD program.

    ---
    api: [API-FORGE]
    architecture: [ARCH-MODEL-01, ARCH-IMPORT-01]
    """

    def __init__(
        self,
        backend: Backend | None = None,
        *,
        model_path: Path | str | Iterable[Path | str] = (),
    ) -> None:
        self._backend = backend
        if isinstance(model_path, Path | str):
            model_path = [model_path]
        self._model_path = [Path(folder).resolve() for folder in model_path]
        for folder in self._model_path:
            if not folder.is_dir():
                raise CbfError(f"The model path {folder} is not a folder.")

    def load_model(self, path: Path | str) -> ir.Node:
        """Run a model file and return its model tree.

        ---
        api: [API-LOAD-MODEL]
        """
        return load(Path(path), self._model_path)

    def list_files(self, path: Path | str) -> list[ListedFile]:
        """List the files that a model uses, without running it.

        ---
        api: [API-LIST-FILES]
        """
        return list_files(Path(path), self._model_path)

    def build(self, model: ir.Node) -> None:
        """Translate the whole model, then build it in an empty design.

        ---
        api: [API-BUILD]
        """
        backend = self._require_backend()
        commands = backend.translate(model)
        backend.clear()
        backend.send(commands)

    def measure(self) -> list[Measurement]:
        """Measure every solid in the design.

        ---
        api: [API-MEASURE]
        """
        return self._require_backend().measure()

    def picture(self) -> bytes:
        """Draw the design and return a PNG file.

        ---
        api: [API-PICTURE]
        """
        return self._require_backend().picture()

    def save(self, path: Path | str) -> None:
        """Save the design; the ending of the file name chooses the kind of file.

        ---
        api: [API-SAVE]
        """
        self._require_backend().save(Path(path))

    def __enter__(self) -> Self:
        self._require_backend().start()
        return self

    def __exit__(self, *_: object) -> None:
        self._require_backend().stop()

    def _require_backend(self) -> Backend:
        if self._backend is None:
            raise BackendError("Choose a backend first, as in Forge(backend).")
        return self._backend
