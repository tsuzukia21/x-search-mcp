"""X API v2 HTTP クライアント。"""

from __future__ import annotations

import httpx

from .errors import (
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    UpstreamError,
)

_BASE_URL = "https://api.x.com/2"


class XApiClient:
    def __init__(self, bearer_token: str, timeout: float = 10.0) -> None:
        self._client = httpx.AsyncClient(
            base_url=_BASE_URL,
            headers={
                "Authorization": f"Bearer {bearer_token}",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    async def search_recent_tweets(
        self,
        query: str,
        max_results: int,
        start_time: str | None = None,
        end_time: str | None = None,
    ) -> dict:
        params: dict[str, str | int] = {
            "query": query,
            "max_results": max_results,
            "expansions": "author_id",
            "tweet.fields": "created_at,public_metrics,lang,author_id,note_tweet",
            "user.fields": "username,name",
        }
        if start_time is not None:
            params["start_time"] = start_time
        if end_time is not None:
            params["end_time"] = end_time
        return await self._request("GET", "/tweets/search/recent", params=params)

    async def get_tweet(self, tweet_id: str) -> dict:
        params = {
            "expansions": "author_id",
            "tweet.fields": "created_at,public_metrics,lang,author_id,note_tweet",
            "user.fields": "username,name",
        }
        return await self._request("GET", f"/tweets/{tweet_id}", params=params)

    async def get_user_by_username(self, username: str) -> dict:
        params = {
            "user.fields": "description,public_metrics",
        }
        return await self._request(
            "GET", f"/users/by/username/{username}", params=params
        )

    async def _request(
        self, method: str, path: str, *, params: dict | None = None
    ) -> dict:
        try:
            resp = await self._client.request(method, path, params=params)
        except httpx.HTTPError as e:
            raise UpstreamError(
                f"HTTP request failed: {e}", status_code="-"
            ) from e

        if resp.is_success:
            return resp.json()

        self._raise_for_status(resp)

    def _raise_for_status(self, resp: httpx.Response) -> None:
        detail = self._extract_detail(resp)
        status = resp.status_code

        if status == 400:
            raise BadRequestError(detail, status_code=status)
        if status == 401:
            raise AuthenticationError(detail, status_code=status)
        if status == 403:
            raise PermissionError(detail, status_code=status)
        if status == 404:
            raise NotFoundError(detail, status_code=status)
        if status == 429:
            reset = resp.headers.get("x-rate-limit-reset")
            if reset:
                detail = f"{detail} (reset at {reset})"
            raise RateLimitError(detail, status_code=status)
        raise UpstreamError(detail, status_code=status)

    @staticmethod
    def _extract_detail(resp: httpx.Response) -> str:
        try:
            body = resp.json()
            if "detail" in body:
                return body["detail"]
            if "title" in body:
                return body["title"]
            if "errors" in body:
                return str(body["errors"])
            return resp.text
        except Exception:
            return resp.text
