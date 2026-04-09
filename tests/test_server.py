"""server モジュールの結合テスト（クライアントをモック）。"""

from unittest.mock import AsyncMock, patch

import pytest

from x_search_mcp.errors import BadRequestError, ConfigurationError, InvalidTweetIdError, InvalidUsernameError, UpstreamError
from x_search_mcp.server import (
    _format_tweet,
    _format_user,
    get_tweet,
    get_user_by_username,
    search_recent_tweets,
)


class TestFormatTweet:
    def test_basic(self):
        tweet = {
            "id": "123",
            "text": "hello",
            "created_at": "2026-04-09T12:00:00Z",
            "author_id": "1",
            "lang": "en",
            "public_metrics": {
                "like_count": 10,
                "retweet_count": 2,
                "reply_count": 1,
                "quote_count": 0,
            },
        }
        user = {"id": "1", "username": "jack", "name": "Jack"}
        result = _format_tweet(tweet, user)
        assert result["id"] == "123"
        assert result["author_username"] == "jack"
        assert result["author_name"] == "Jack"
        assert result["metrics"]["like"] == 10
        assert result["metrics"]["retweet"] == 2
        assert result["url"] == "https://x.com/jack/status/123"


class TestFormatUser:
    def test_basic(self):
        user = {
            "id": "1",
            "username": "jack",
            "name": "Jack",
            "description": "hello",
            "public_metrics": {
                "followers_count": 100,
                "following_count": 50,
                "tweet_count": 500,
            },
        }
        result = _format_user(user)
        assert result["username"] == "jack"
        assert result["metrics"]["followers"] == 100
        assert result["url"] == "https://x.com/jack"


@pytest.mark.asyncio
class TestSearchRecentTweets:
    @patch("x_search_mcp.server._get_client")
    async def test_success(self, mock_get_client):
        mock_client = AsyncMock()
        mock_client.search_recent_tweets.return_value = {
            "data": [
                {
                    "id": "1",
                    "text": "tweet",
                    "created_at": "2026-04-09T00:00:00Z",
                    "author_id": "10",
                    "lang": "en",
                    "public_metrics": {
                        "like_count": 5,
                        "retweet_count": 1,
                        "reply_count": 0,
                        "quote_count": 0,
                    },
                }
            ],
            "includes": {"users": [{"id": "10", "username": "bob", "name": "Bob"}]},
        }
        mock_get_client.return_value = mock_client

        result = await search_recent_tweets(query="test")
        assert len(result) == 1
        assert result[0]["author_username"] == "bob"

    @patch("x_search_mcp.server._get_client")
    async def test_empty_results(self, mock_get_client):
        mock_client = AsyncMock()
        mock_client.search_recent_tweets.return_value = {"meta": {"result_count": 0}}
        mock_get_client.return_value = mock_client

        result = await search_recent_tweets(query="nothing")
        assert result == []

    async def test_empty_query(self):
        with pytest.raises(BadRequestError, match="empty"):
            await search_recent_tweets(query="")

    async def test_invalid_max_results(self):
        with pytest.raises(BadRequestError):
            await search_recent_tweets(query="test", max_results=5)

    async def test_invalid_start_time(self):
        with pytest.raises(BadRequestError):
            await search_recent_tweets(query="test", start_time="2026/04/01")

    async def test_start_after_end(self):
        with pytest.raises(BadRequestError, match="before"):
            await search_recent_tweets(
                query="test",
                start_time="2026-04-02T00:00:00Z",
                end_time="2026-04-01T00:00:00Z",
            )


@pytest.mark.asyncio
class TestGetTweet:
    @patch("x_search_mcp.server._get_client")
    async def test_from_url(self, mock_get_client):
        mock_client = AsyncMock()
        mock_client.get_tweet.return_value = {
            "data": {
                "id": "123",
                "text": "hi",
                "created_at": "2026-04-09T00:00:00Z",
                "author_id": "10",
                "lang": "en",
                "public_metrics": {
                    "like_count": 0,
                    "retweet_count": 0,
                    "reply_count": 0,
                    "quote_count": 0,
                },
            },
            "includes": {"users": [{"id": "10", "username": "user", "name": "User"}]},
        }
        mock_get_client.return_value = mock_client

        result = await get_tweet("https://x.com/user/status/123")
        assert result["id"] == "123"
        assert result["author_username"] == "user"

    async def test_invalid_url(self):
        with pytest.raises(InvalidTweetIdError):
            await get_tweet("https://example.com/foo")


@pytest.mark.asyncio
class TestGetUserByUsername:
    @patch("x_search_mcp.server._get_client")
    async def test_with_at(self, mock_get_client):
        mock_client = AsyncMock()
        mock_client.get_user_by_username.return_value = {
            "data": {
                "id": "1",
                "username": "jack",
                "name": "Jack",
                "description": "bio",
                "public_metrics": {
                    "followers_count": 100,
                    "following_count": 50,
                    "tweet_count": 500,
                },
            }
        }
        mock_get_client.return_value = mock_client

        result = await get_user_by_username("@jack")
        assert result["username"] == "jack"

    async def test_invalid_username(self):
        with pytest.raises(InvalidUsernameError):
            await get_user_by_username("@invalid-name")
