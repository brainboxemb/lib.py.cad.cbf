"""The parameters of a model, and how to calculate with them.

---
architecture: [ARCH-PARAMETER-01]
"""

from cbf.frontend.parameters import cadmath
from cbf.frontend.parameters.configurations import Configuration, Configurations
from cbf.frontend.parameters.expression import Expression, text_of
from cbf.frontend.parameters.parameter import Parameter, Type

__all__ = [
    "Configuration",
    "Configurations",
    "Expression",
    "Parameter",
    "Type",
    "cadmath",
    "text_of",
]
