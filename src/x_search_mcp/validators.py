"""ローカル引数検証。"""

from __future__ import annotations

import re

from .errors import BadRequestError, InvalidTweetIdError, InvalidUsernameError
from .parsers import parse_iso8601_utc

_USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{1,15}$")


def validate_max_results(value: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise BadRequestError("max_results must be an integer", status_code="-")
    if not (10 <= value <= 100):
        raise BadRequestError(
            f"max_results must be between 10 and 100, got {value}", status_code="-"
        )


def validate_iso8601_utc(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise BadRequestError(
            f"{field_name} must be ISO 8601 UTC format ending with 'Z'",
            status_code="-",
        )
    try:
        parse_iso8601_utc(value)
    except (ValueError, TypeError) as e:
        raise BadRequestError(
            f"{field_name} is not valid ISO 8601: {e}", status_code="-"
        ) from e


def validate_time_range(
    start_time: str | None, end_time: str | None
) -> None:
    if start_time is not None and end_time is not None:
        st = parse_iso8601_utc(start_time)
        et = parse_iso8601_utc(end_time)
        if st >= et:
            raise BadRequestError(
                "start_time must be before end_time", status_code="-"
            )


def validate_username(value: str) -> None:
    if not _USERNAME_PATTERN.fullmatch(value):
        raise InvalidUsernameError(f"Invalid username: {value}")


def validate_tweet_id(value: str) -> None:
    if not re.fullmatch(r"\d+", value):
        raise InvalidTweetIdError(f"Invalid tweet ID: {value}")
