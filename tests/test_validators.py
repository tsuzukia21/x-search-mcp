"""validators モジュールのテスト。"""

import pytest

from x_search_mcp.errors import BadRequestError, InvalidTweetIdError, InvalidUsernameError
from x_search_mcp.validators import (
    validate_iso8601_utc,
    validate_max_results,
    validate_time_range,
    validate_tweet_id,
    validate_username,
)


class TestValidateMaxResults:
    def test_valid_min(self):
        validate_max_results(10)

    def test_valid_max(self):
        validate_max_results(100)

    def test_valid_middle(self):
        validate_max_results(50)

    def test_too_low(self):
        with pytest.raises(BadRequestError, match="between 10 and 100"):
            validate_max_results(5)

    def test_too_high(self):
        with pytest.raises(BadRequestError, match="between 10 and 100"):
            validate_max_results(101)

    def test_zero(self):
        with pytest.raises(BadRequestError):
            validate_max_results(0)


class TestValidateIso8601Utc:
    def test_valid(self):
        validate_iso8601_utc("2026-04-01T00:00:00Z", "start_time")

    def test_no_z_suffix(self):
        with pytest.raises(BadRequestError, match="ISO 8601 UTC"):
            validate_iso8601_utc("2026-04-01T00:00:00", "start_time")

    def test_invalid_format(self):
        with pytest.raises(BadRequestError):
            validate_iso8601_utc("2026/04/01", "start_time")


class TestValidateTimeRange:
    def test_valid_range(self):
        validate_time_range("2026-04-01T00:00:00Z", "2026-04-02T00:00:00Z")

    def test_none_values(self):
        validate_time_range(None, None)
        validate_time_range("2026-04-01T00:00:00Z", None)
        validate_time_range(None, "2026-04-02T00:00:00Z")

    def test_start_equals_end(self):
        with pytest.raises(BadRequestError, match="before"):
            validate_time_range("2026-04-01T00:00:00Z", "2026-04-01T00:00:00Z")

    def test_start_after_end(self):
        with pytest.raises(BadRequestError, match="before"):
            validate_time_range("2026-04-02T00:00:00Z", "2026-04-01T00:00:00Z")


class TestValidateUsername:
    def test_valid(self):
        validate_username("jack")

    def test_valid_with_numbers(self):
        validate_username("user123")

    def test_valid_with_underscore(self):
        validate_username("user_name")

    def test_max_length(self):
        validate_username("a" * 15)

    def test_too_long(self):
        with pytest.raises(InvalidUsernameError):
            validate_username("a" * 16)

    def test_invalid_chars(self):
        with pytest.raises(InvalidUsernameError):
            validate_username("invalid-name")

    def test_empty(self):
        with pytest.raises(InvalidUsernameError):
            validate_username("")


class TestValidateTweetId:
    def test_valid(self):
        validate_tweet_id("1234567890")

    def test_non_numeric(self):
        with pytest.raises(InvalidTweetIdError):
            validate_tweet_id("abc123")

    def test_empty(self):
        with pytest.raises(InvalidTweetIdError):
            validate_tweet_id("")
