"""入力値のパース・正規化。"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from .errors import InvalidTweetIdError

_TWEET_URL_PATTERN = re.compile(
    r"^https?://(?:mobile\.)?(?:x|twitter)\.com/[^/]+/status/(\d+)/?(?:\?.*)?$"
)


def parse_tweet_id_or_url(value: str) -> str:
    """Tweet ID または URL 文字列から Tweet ID を抽出して返す。"""
    value = value.strip()
    if re.fullmatch(r"\d+", value):
        return value
    m = _TWEET_URL_PATTERN.match(value)
    if m:
        return m.group(1)
    raise InvalidTweetIdError(f"Invalid tweet ID or URL: {value}")


def normalize_username(value: str) -> str:
    """先頭の ``@`` を除去して返す。"""
    value = value.strip()
    if value.startswith("@"):
        return value[1:]
    return value


def parse_iso8601_utc(value: str) -> datetime:
    """末尾 ``Z`` の ISO 8601 文字列を UTC datetime に変換する。"""
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
