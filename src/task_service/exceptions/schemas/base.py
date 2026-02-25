"""An error message schema."""

from pydantic import BaseModel, ConfigDict, Field


class ErrorMessage(BaseModel):
    """
    Standard schema for API error responses.

    - `message`: Descriptive text explaining the error.
    - `code_error`: Identifier for the error type, used for programmatic handling.

    This schema helps clients understand why a request failed and what type of error occurred.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"message": "{field description}", "code_error": "wrong_{field}"},
            ],
        }
    )

    message: str = Field(
        ...,
        description="this is desc",
        examples=[
            "{model} not found",
        ],
    )
    code_error: str = Field(
        ...,
        description="this is desc",
        examples=[
            "{model}NotFound",
        ],
    )
