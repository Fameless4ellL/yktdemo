"""Base app error."""

from typing import Union

from .schemas import ErrorMessage


class BaseAppError(Exception):
    """Base app error class."""

    def __init__(
        self,
        name: Union[ErrorMessage, str],
    ) -> None:
        """Initialize a new base app error class."""
        self.name = name


class NotFoundError(BaseAppError):
    """Not found error class."""


class ValuePydanticError(BaseAppError):
    """Value pydantic error class."""


class BadRequestError(BaseAppError):
    """Bad request error class."""


class UnavailableServiceError(BaseAppError):
    """Unavailable service error class."""
