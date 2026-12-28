"""Errors and warnings that a model author can meet."""


class CbfError(Exception):
    """Base class of every error raised by CBF."""


class InvalidModelError(CbfError):
    """The model itself is wrong, for example a negative size."""


class NotSupportedError(CbfError):
    """The chosen backend cannot build this model. Nothing was built."""


class BackendError(CbfError):
    """The CAD program refused a command or could not be started."""


class SeparatePiecesWarning(UserWarning):
    """A cut or an intersection made a solid fall apart. The model is still built."""
