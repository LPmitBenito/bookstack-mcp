"""Validated environment configuration."""

import os
from typing import cast

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    TypeAdapter,
    ValidationError,
    field_validator,
)


class Settings(BaseModel):
    """BookStack API connection settings."""

    model_config = ConfigDict(frozen=True)
    url: HttpUrl
    token_id: str = Field(min_length=1)
    token_secret: str = Field(min_length=1)
    read_only: bool = True

    @field_validator("url")
    @classmethod
    def root_url(cls, value: HttpUrl) -> HttpUrl:
        if value.path not in ("", "/"):
            raise ValueError("BOOKSTACK_URL must be the instance root URL, without a path")
        if value.scheme != "https" and value.host not in ("localhost", "127.0.0.1"):
            raise ValueError("BOOKSTACK_URL must use HTTPS except for localhost")
        return value

    @classmethod
    def from_env(cls) -> "Settings":
        values = {
            "BOOKSTACK_URL": os.getenv("BOOKSTACK_URL"),
            "BOOKSTACK_TOKEN_ID": os.getenv("BOOKSTACK_TOKEN_ID"),
            "BOOKSTACK_TOKEN_SECRET": os.getenv("BOOKSTACK_TOKEN_SECRET"),
        }
        missing = [key for key, value in values.items() if not value]
        if missing:
            raise ValueError("Missing required environment variable(s): " + ", ".join(missing))
        read_only_raw = os.getenv("BOOKSTACK_READ_ONLY", "true").strip().lower()
        if read_only_raw not in {"true", "1", "yes", "false", "0", "no"}:
            raise ValueError("BOOKSTACK_READ_ONLY must be true or false")
        try:
            return cls(
                url=TypeAdapter(HttpUrl).validate_python(cast(str, values["BOOKSTACK_URL"])),
                token_id=cast(str, values["BOOKSTACK_TOKEN_ID"]),
                token_secret=cast(str, values["BOOKSTACK_TOKEN_SECRET"]),
                read_only=read_only_raw in {"true", "1", "yes"},
            )
        except ValidationError as exc:
            raise ValueError("Invalid BookStack configuration: " + str(exc)) from None
