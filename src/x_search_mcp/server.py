"""X Search MCP Server — FastMCP ツール定義とレスポンス整形。"""

from __future__ import annotations

import os

from fastmcp import FastMCP

from .client import XApiClient
from .errors import ConfigurationError, UpstreamError
from .parsers import normalize_username, parse_tweet_id_or_url
from .validators import (
    validate_iso8601_utc,
    validate_max_results,
    validate_time_range,
    validate_tweet_id,
    validate_username,
)

mcp = FastMCP("x-search")

_client: XApiClient | None = None


def _get_client() -> XApiClient:
    global _client
    if _client is None:
        token = os.environ.get("X_BEARER_TOKEN")
        if not token:
            raise ConfigurationError("X_BEARER_TOKEN environment variable is not set")
        _client = XApiClient(bearer_token=token)
    return _client


def _format_tweet(tweet: dict, user: dict) -> dict:
    pm = tweet.get("public_metrics", {})
    username = user.get("username", "")
    note = tweet.get("note_tweet") or {}
    text = note.get("text") or tweet["text"]
    return {
        "id": tweet["id"],
        "text": text,
        "created_at": tweet.get("created_at", ""),
        "author_username": username,
        "author_name": user.get("name", ""),
        "lang": tweet.get("lang", ""),
        "metrics": {
            "like": pm.get("like_count", 0),
            "retweet": pm.get("retweet_count", 0),
            "reply": pm.get("reply_count", 0),
            "quote": pm.get("quote_count", 0),
        },
        "url": f"https://x.com/{username}/status/{tweet['id']}",
    }


def _build_user_map(includes: dict) -> dict[str, dict]:
    users = includes.get("users", [])
    return {u["id"]: u for u in users}


def _format_user(user: dict) -> dict:
    pm = user.get("public_metrics", {})
    username = user.get("username", "")
    return {
        "id": user["id"],
        "username": username,
        "name": user.get("name", ""),
        "description": user.get("description", ""),
        "metrics": {
            "followers": pm.get("followers_count", 0),
            "following": pm.get("following_count", 0),
            "tweets": pm.get("tweet_count", 0),
        },
        "url": f"https://x.com/{username}",
    }


@mcp.tool()
async def search_recent_tweets(
    query: str,
    max_results: int = 20,
    start_time: str | None = None,
    end_time: str | None = None,
) -> list[dict]:
    """Search recent tweets (last 7 days) using X API v2.

    Args:
        query: Search query. Supports X API v2 operators:
            - from:user / to:user / @user
            - lang:ja / -is:retweet / is:reply
            - min_faves:10 / min_retweets:5
            - "exact phrase" / (A OR B) keyword
        max_results: Number of results (10-100, default 20).
        start_time: ISO 8601 UTC (e.g. 2026-04-01T00:00:00Z).
        end_time: ISO 8601 UTC (e.g. 2026-04-09T00:00:00Z).
    """
    if not query or not query.strip():
        from .errors import BadRequestError

        raise BadRequestError("query must not be empty", status_code="-")

    validate_max_results(max_results)
    if start_time is not None:
        validate_iso8601_utc(start_time, "start_time")
    if end_time is not None:
        validate_iso8601_utc(end_time, "end_time")
    validate_time_range(start_time, end_time)

    client = _get_client()
    raw = await client.search_recent_tweets(
        query=query,
        max_results=max_results,
        start_time=start_time,
        end_time=end_time,
    )

    data = raw.get("data")
    if not data:
        return []

    user_map = _build_user_map(raw.get("includes", {}))
    results = []
    for tweet in data:
        author_id = tweet.get("author_id", "")
        user = user_map.get(author_id)
        if user is None:
            raise UpstreamError(
                f"author_id {author_id} not found in includes.users",
                status_code="-",
            )
        results.append(_format_tweet(tweet, user))
    return results


@mcp.tool()
async def get_tweet(tweet_id_or_url: str) -> dict:
    """Get a single tweet by ID or URL.

    Args:
        tweet_id_or_url: Tweet ID (numeric) or URL.
            Accepted URL formats:
            - https://x.com/{user}/status/{id}
            - https://twitter.com/{user}/status/{id}
            - https://mobile.x.com/{user}/status/{id}
            - https://mobile.twitter.com/{user}/status/{id}
    """
    tweet_id = parse_tweet_id_or_url(tweet_id_or_url)
    validate_tweet_id(tweet_id)

    client = _get_client()
    raw = await client.get_tweet(tweet_id)

    tweet_data = raw.get("data")
    if not tweet_data:
        raise UpstreamError("No tweet data in response", status_code="-")

    user_map = _build_user_map(raw.get("includes", {}))
    author_id = tweet_data.get("author_id", "")
    user = user_map.get(author_id)
    if user is None:
        raise UpstreamError(
            f"author_id {author_id} not found in includes.users",
            status_code="-",
        )
    return _format_tweet(tweet_data, user)


@mcp.tool()
async def get_user_by_username(username: str) -> dict:
    """Get user profile by username.

    Args:
        username: X username (with or without leading @).
    """
    username = normalize_username(username)
    validate_username(username)

    client = _get_client()
    raw = await client.get_user_by_username(username)

    user_data = raw.get("data")
    if not user_data:
        raise UpstreamError("No user data in response", status_code="-")

    return _format_user(user_data)


def main() -> None:
    token = os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise ConfigurationError("X_BEARER_TOKEN environment variable is not set")
    mcp.run()


if __name__ == "__main__":
    main()
