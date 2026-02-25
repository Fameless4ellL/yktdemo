"""Exception handlers."""

from http import HTTPStatus
from typing import Union

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from .exceptions.base import (
    BadRequestError,
    NotFoundError,
    UnavailableServiceError,
    ValuePydanticError,
)


class ApiException(HTTPException):
    """Api exception class."""

    def __init__(
        self,
        name: Union[str, dict],
        status_code: Union[HTTPStatus, int] = HTTPStatus.BAD_REQUEST,
    ) -> None:
        """Initialize api exception class."""
        self.name = name
        self.status_code = status_code or HTTPStatus.BAD_REQUEST


def add_exception_handlers(app: FastAPI) -> None:
    """App exception handlers."""

    @app.exception_handler(ApiException)
    async def unicorn_exception_handler(_: Request, exc: ApiException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder(exc.name),
        )

    @app.exception_handler(NotFoundError)
    async def not_found_exception_handler(
        _: Request,
        exc: NotFoundError,
        status_code: int = status.HTTP_404_NOT_FOUND,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder(exc.name),
        )

    @app.exception_handler(ValuePydanticError)
    async def value_error_exception_handler(
        _: Request,
        exc: ValuePydanticError,
        status_code: int = status.HTTP_422_UNPROCESSABLE_ENTITY,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder(exc.name),
        )

    @app.exception_handler(BadRequestError)
    async def bad_request_error_exception_handler(
        _: Request,
        exc: BadRequestError,
        status_code: int = status.HTTP_400_BAD_REQUEST,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder(exc.name),
        )

    @app.exception_handler(UnavailableServiceError)
    async def service_unavaulable(
        _: Request,
        exc: UnavailableServiceError,
        status_code: int = status.HTTP_503_SERVICE_UNAVAILABLE,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder(exc.name),
        )
