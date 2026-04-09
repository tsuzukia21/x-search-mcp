"""parsers モジュールのテスト。"""

import pytest

from x_search_mcp.errors import InvalidTweetIdError
from x_search_mcp.parsers import normalize_username, parse_iso8601_utc, parse_tweet_id_or_url


class TestParseTweetIdOrUrl:
    def test_numeric_id(self):
        assert parse_tweet_id_or_url("1234567890") == "1234567890"

    def test_x_com_url(self):
        assert parse_tweet_id_or_url("https://x.com/user/status/123") == "123"

    def test_twitter_com_url(self):
        assert parse_tweet_id_or_url("https://twitter.com/user/status/456") == "456"

    def test_mobile_x_com_url(self):
        assert parse_tweet_id_or_url("https://mobile.x.com/user/status/789") == "789"

    def test_mobile_twitter_com_url(self):
        assert parse_tweet_id_or_url("https://mobile.twitter.com/u/status/111") == "111"

    def test_trailing_slash(self):
        assert parse_tweet_id_or_url("https://x.com/user/status/123/") == "123"

    def test_query_string(self):
        assert parse_tweet_id_or_url("https://x.com/user/status/123?s=20") == "123"

    def test_extra_path_raises(self):
        with pytest.raises(InvalidTweetIdError):
            parse_tweet_id_or_url("https://x.com/user/status/123/retweets")

    def test_invalid_url_raises(self):
        with pytest.raises(InvalidTweetIdError):
            parse_tweet_id_or_url("https://example.com/foo")

    def test_empty_string_raises(self):
        with pytest.raises(InvalidTweetIdError):
            parse_tweet_id_or_url("")

    def test_random_text_raises(self):
        with pytest.raises(InvalidTweetIdError):
            parse_tweet_id_or_url("not-a-tweet")


class TestNormalizeUsername:
    def test_with_at(self):
        assert normalize_username("@jack") == "jack"

    def test_without_at(self):
        assert normalize_username("jack") == "jack"

    def test_strips_whitespace(self):
        assert normalize_username(" @jack ") == "jack"


class TestParseIso8601Utc:
    def test_valid(self):
        dt = parse_iso8601_utc("2026-04-01T00:00:00Z")
        assert dt.year == 2026
        assert dt.month == 4
        assert dt.day == 1

    def test_with_fractional_seconds(self):
        dt = parse_iso8601_utc("2026-04-01T12:30:45.123Z")
        assert dt.second == 45
