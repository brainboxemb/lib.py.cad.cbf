"""Build every example in a CAD program and keep what came out of it.

---
rules: [EX-01]
"""

import json
from dataclasses import asdict
from pathlib import Path

from cbf.backends import BACKENDS
from cbf.errors import CbfError
from cbf.forge import Forge


def run(root: Path, output: Path, programs: list[str]) -> tuple[int, list[str]]:
    """Return how many examples were built and the problems that came up."""
    count, problems = 0, []
    for program in programs:
        folder = output / program
        folder.mkdir(parents=True, exist_ok=True)
        for path in sorted((root / "examples").glob("*.py")):
            count += 1
            result = {"commands": [], "solids": [], "problem": ""}
            picture = folder / f"{path.stem}.png"
            picture.unlink(missing_ok=True)
            backend = BACKENDS[program]()
            forge = Forge(backend)
            try:
                model = forge.load_model(path)
                result["commands"] = [
                    {"name": command.name, "params": command.params}
                    for command in backend.translate(model)
                ]
                with forge:
                    forge.build(model)
                    result["solids"] = [asdict(solid) for solid in forge.measure()]
                    picture.write_bytes(forge.picture())
            except CbfError as error:
                result["problem"] = str(error)
                problems.append(f"{path.name} in {program}: {error}")
            text = json.dumps(result, indent=1)
            (folder / f"{path.stem}.json").write_text(text, encoding="utf-8")
    return count, problems
