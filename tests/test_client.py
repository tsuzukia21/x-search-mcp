"""client モジュールのテスト（respx で HTTP モック）。"""

import pytest
import respx
import httpx

from x_search_mcp.client import XApiClient
from x_search_mcp.errors import (
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    UpstreamError,
)


@pytest.fixture
def client():
    return XApiClient(bearer_token="test-token")


@pytest.mark.asyncio
class TestSearchRecentTweets:
    @respx.mock
    async def test_success(self, client):
        respx.get("https://api.x.com/2/tweets/search/recent").mock(
            return_value=httpx.Response(200, json={"data": [], "meta": {}})
        )
        result = await client.search_recent_tweets(query="test", max_results=10)
        assert result == {"data": [], "meta": {}}

    @respx.mock
    async def test_400(self, client):
        respx.get("https://api.x.com/2/tweets/search/recent").mock(
            return_value=httpx.Response(400, json={"detail": "bad query"})
        )
        with pytest.raises(BadRequestError, match="bad query"):
            await client.search_recent_tweets(query="bad", max_results=10)


@pytest.mark.asyncio
class TestGetTweet:
    @respx.mock
    async def test_success(self, client):
        respx.get("https://api.x.com/2/tweets/123").mock(
            return_value=httpx.Response(200, json={"data": {"id": "123"}})
        )
        result = await client.get_tweet("123")
        assert result["data"]["id"] == "123"

    @respx.mock
    async def test_404(self, client):
        respx.get("https://api.x.com/2/tweets/999").mock(
            return_value=httpx.Response(404, json={"detail": "Not Found"})
        )
        with pytest.raises(NotFoundError):
            await client.get_tweet("999")


@pytest.mark.asyncio
class TestGetUserByUsername:
    @respx.mock
    async def test_success(self, client):
        respx.get("https://api.x.com/2/users/by/username/jack").mock(
            return_value=httpx.Response(200, json={"data": {"id": "1", "username": "jack"}})
        )
        result = await client.get_user_by_username("jack")
        assert result["data"]["username"] == "jack"


@pytest.mark.asyncio
class TestErrorMapping:
    @respx.mock
    async def test_401(self, client):
        respx.get("https://api.x.com/2/tweets/1").mock(
            return_value=httpx.Response(401, json={"title": "Unauthorized"})
        )
        with pytest.raises(AuthenticationError):
            await client.get_tweet("1")

    @respx.mock
    async def test_403(self, client):
        respx.get("https://api.x.com/2/tweets/1").mock(
            return_value=httpx.Response(403, json={"detail": "Forbidden"})
        )
        with pytest.raises(PermissionError):
            await client.get_tweet("1")

    @respx.mock
    async def test_429_with_reset(self, client):
        respx.get("https://api.x.com/2/tweets/1").mock(
            return_value=httpx.Response(
                429,
                json={"detail": "Too Many Requests"},
                headers={"x-rate-limit-reset": "1700000000"},
            )
        )
        with pytest.raises(RateLimitError, match="reset at 1700000000"):
            await client.get_tweet("1")

    @respx.mock
    async def test_500(self, client):
        respx.get("https://api.x.com/2/tweets/1").mock(
            return_value=httpx.Response(500, text="Internal Server Error")
        )
        with pytest.raises(UpstreamError):
            await client.get_tweet("1")
