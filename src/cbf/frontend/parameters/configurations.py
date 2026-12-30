"""Give one model several sizes, each with a name.

---
architecture: [ARCH-CONFIGURATION-01]
complexity: medium
reason: It explains every way in which an author can give a wrong table.
"""

from typing import Any

from cbf.errors import InvalidModelError
from cbf.frontend.parameters.parameter import IMPORTED, Parameter
from cbf.frontend.source import model_frame
from cbf.ir import Source
from cbf.ir.linked import Calculation, value_of

_LONGEST = 128


class Configuration:
    """A name, and the values that parameters have under that name.

    ---
    api: [API-CONFIGURATION]
    rules: [CONFIGURATION-01, CONFIGURATION-02]
    architecture: [ARCH-CONFIGURATION-01]
    """

    def __init__(self, name: str, /, **values: float) -> None:
        self.name = _checked_name(name)
        self.values = values


class Configurations:
    """A model with a table of sizes, from which you choose in the CAD program.

    ---
    api: [API-CONFIGURATIONS]
    rules: [CONFIGURATION-01, CONFIGURATION-02, CONFIGURATION-04]
    architecture: [ARCH-CONFIGURATION-01]
    """

    def __new__(
        cls, model: Any, *configurations: Configuration, active: str | None = None
    ) -> Any:
        """Give only the model when another model file imports this one.

        ---
        rules: [CONFIGURATION-04]
        """
        if IMPORTED in model_frame().f_globals:
            return model
        return object.__new__(cls)

    def __init__(
        self, model: Any, *configurations: Configuration, active: str | None = None
    ) -> None:
        frame = model_frame()
        self.model = model
        self.line = Source(frame.f_code.co_filename, frame.f_lineno)
        self.rows = configurations
        _refuse_rows(configurations)
        self.active = self._find(active)
        self.parameters = {
            name: value
            for name, value in frame.f_globals.items()
            if isinstance(value, Parameter)
        }
        for row in configurations:
            for name, value in row.values.items():
                self._check(row, name, value)

    def _find(self, active: str | None) -> Configuration:
        """Return the configuration that a new design shows."""
        for row in self.rows:
            if active is None or row.name == active:
                return row
        names = ", ".join(repr(row.name) for row in self.rows)
        raise InvalidModelError(
            f"active must be the name of a configuration, got {active!r}. There are "
            f"{names}."
        )

    def _check(self, row: Configuration, name: str, value: object) -> None:
        """Refuse a name that is no parameter, and a value that does not fit it.

        ---
        rules: [CONFIGURATION-02]
        """
        if name not in self.parameters:
            raise InvalidModelError(
                f"Configuration {row.name!r} gives {name} a value, and there is no "
                f"parameter with that name. Make it first, as in {name} = "
                f"Parameter(80)."
            )
        if isinstance(value, Calculation):
            raise InvalidModelError(
                f"Configuration {row.name!r} needs a number for {name}, and not a "
                f"calculation with a parameter. Use cadmath.value(...), or give {name} "
                "that calculation as its normal value."
            )
        try:
            self.parameters[name].check(value)
        except InvalidModelError as error:
            message = f"Configuration {row.name!r}, {name}: {error}"
            raise InvalidModelError(message) from None

    def changes(self, row: Configuration) -> dict[tuple[int, int], float]:
        """Return the values of a configuration, by the place that makes a parameter."""
        return {
            self.parameters[name].place: value for name, value in row.values.items()
        }

    def refuse_other_values(self, row: Configuration) -> None:
        """Check that the file really ran with the values of a configuration.

        ---
        rules: [CONFIGURATION-03]
        """
        for name, value in row.values.items():
            made = self.parameters.get(name)
            if made is None or value_of(made) != value:
                raise InvalidModelError(
                    f"{name} does not get the value {value!r} of this configuration. "
                    f"Make it once at the top of the file, as in {name} = "
                    "Parameter(80)."
                )


def _checked_name(name: object) -> str:
    if not isinstance(name, str) or not name.strip():
        raise InvalidModelError(
            "A configuration needs a name, as in Configuration('Small', size=60), got "
            f"{name!r}."
        )
    name = name.strip()
    if len(name.encode()) > _LONGEST:
        raise InvalidModelError(
            f"The name of a configuration has at most {_LONGEST} characters, and "
            f"{name[:20]!r}... is longer."
        )
    return name


def _refuse_rows(rows: tuple[object, ...]) -> None:
    """Refuse a table that says nothing, or the same name twice.

    ---
    rules: [CONFIGURATION-02]
    """
    for row in rows:
        if not isinstance(row, Configuration):
            raise InvalidModelError(
                "After the model, Configurations needs one or more of "
                f"Configuration('Small', size=60), got {row!r}."
            )
    if not any(row.values for row in rows):
        raise InvalidModelError(
            "Configurations needs a configuration that gives a parameter a value, as "
            "in Configuration('Small', size=60)."
        )
    names = [row.name for row in rows]
    for name in names:
        if names.count(name) > 1:
            raise InvalidModelError(f"Two configurations have the name {name!r}.")
