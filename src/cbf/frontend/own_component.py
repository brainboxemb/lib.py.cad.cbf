"""Make components of a class that the author wrote.

---
architecture: [ARCH-COMPONENT-01, ARCH-OWN-01, ARCH-COMPENSATION-01]
complexity: medium
reason: What a component class is, and how its name is made, belong together.
"""

from enum import Enum
from typing import Any

from cbf.errors import InvalidModelError
from cbf.frontend.compensation import Compensation, compensation_of
from cbf.frontend.component import Component
from cbf.frontend.material import Material, Materials, color_of, material_of
from cbf.frontend.parameters import Expression, text_of
from cbf.frontend.solid.own import sizes_of
from cbf.frontend.solid.solid import Solid


class ComponentClass:
    """A class of the author that gives a component instead of a solid.

    ---
    rules: [COMPONENT-06, COMPONENT-07, COMPONENT-13, COMPENSATION-03]
    architecture: [ARCH-COMPONENT-01]
    """

    def __init__(
        self,
        kind: type[Solid],
        name: str,
        look: dict[str, Any],
        compensation: Compensation | None,
    ) -> None:
        self._kind = kind
        self._name = name
        self._look = look
        self._compensation = compensation
        self.__doc__ = kind.__doc__

    def __call__(self, **sizes: Any) -> Component:
        """Make the solid in a component of its own."""
        numbers = {name: size for name, size in sizes.items() if not _is_linked(size)}
        name = self._name + _differing(self._kind, numbers)
        with Component(name, **self._look) as made:
            if len(numbers) < len(sizes):
                made._part.linked_name = self._name + _differing(self._kind, sizes)
            self._make(sizes)
        return made

    def _make(self, sizes: dict[str, Any]) -> None:
        """Make the solid. build() runs in __init__(), so the compensation is first."""
        solid = self._kind.__new__(self._kind)
        if self._compensation is not None:
            vars(solid)["compensation"] = self._compensation
        solid.__init__(**sizes)

    def __mro_entries__(self, _: object) -> tuple[type[Solid]]:
        """Let another class extend the class of the author, which is a solid."""
        return (self._kind,)

    def __getattr__(self, name: str) -> Any:
        """Return what is in the class itself, such as a size."""
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._kind, name)


def component(
    kind: Any = None,
    *,
    name: str | None = None,
    color: str | None = None,
    material: Material | Materials | None = None,
    compensation: Compensation | None = None,
) -> Any:
    """Make components of a class of your own, instead of solids.

    ---
    api: [API-COMPONENT-CLASS]
    rules: [COMPONENT-06, COMPONENT-07, COMPONENT-08, COMPONENT-09, COMPENSATION-03]
    architecture: [ARCH-COMPONENT-01, ARCH-MATERIAL-01, ARCH-COMPENSATION-01]
    """
    color_of(color)
    material_of(material)
    compensation_of(compensation)
    look = {"color": color, "material": material}
    if kind is None:
        return lambda below: component(
            below, name=name, compensation=compensation, **look
        )
    if isinstance(kind, ComponentClass):
        name = kind._name if name is None else name
        given = {key: value for key, value in look.items() if value is not None}
        look = kind._look | given
        compensation = kind._compensation if compensation is None else compensation
        kind = kind._kind
    if not isinstance(kind, type) or not hasattr(kind, "build"):
        raise InvalidModelError(
            "component works on a class of your own that has a method build(). Use "
            'with Component("...") for other solids.'
        )
    if compensation is not None and hasattr(kind, "compensation"):
        raise InvalidModelError(
            f"{kind.__name__} already has something else with the name compensation. "
            "Give that another name."
        )
    name = kind.__name__ if name is None else name
    return ComponentClass(_as_solid(kind), name, look, compensation)


def _as_solid(kind: type) -> type[Solid]:
    """Let an ordinary class with build() make a solid, as if it extends Solid.

    ---
    rules: [COMPONENT-06]
    """
    if issubclass(kind, Solid):
        return kind
    if kind.__init__ is not object.__init__:
        raise InvalidModelError(
            f"{kind.__name__} cannot have a method __init__(). Put its sizes at the "
            "top of the class, as in bore = 10, and use self.bore in build()."
        )
    about = {"__module__": kind.__module__, "__doc__": kind.__doc__}
    return type(kind.__name__, (kind, Solid), about)


def _differing(kind: type[Solid], given: dict[str, Any]) -> str:
    """Write the sizes that differ from the class, in the order of the class.

    ---
    rules: [COMPONENT-07]
    """
    sizes = [
        f"{name}={_text(given[name])}"
        for name, usual in sizes_of(kind, Solid).items()
        if name in given and _differs(given[name], usual)
    ]
    return f" ({', '.join(sizes)})" if sizes else ""


def _is_linked(value: object) -> bool:
    """Tell whether a size follows a parameter, which the CAD program shows itself."""
    return isinstance(value, Expression)


def _differs(value: object, usual: object) -> bool:
    """Tell whether a size is another one than in the class.

    A number and a size that follows a parameter always differ, also when they are the
    same at this moment.
    """
    if isinstance(value, Expression) or isinstance(usual, Expression):
        return value is not usual
    return value != usual


def _text(value: object) -> str:
    """Write a size; 12 and 12.0 are the same, so they get the same text."""
    if isinstance(value, Expression):
        return text_of(value)
    if isinstance(value, Enum):
        return value.name
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)
