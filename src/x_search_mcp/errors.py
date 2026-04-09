"""X Search MCP 共通例外クラス定義。"""

from __future__ import annotations


class XSearchMCPError(Exception):
    """X Search MCP の全例外の基底クラス。"""

    error_type: str = "XSearchMCPError"
    status_code: str | int = "-"
    detail: str = ""

    def __init__(self, detail: str, status_code: str | int = "-") -> None:
        self.detail = detail
        self.status_code = status_code
        super().__init__(str(self))

    def __str__(self) -> str:
        return f"[{self.error_type}] status={self.status_code}: {self.detail}"


class ConfigurationError(XSearchMCPError):
    error_type = "ConfigurationError"

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code="-")


class BadRequestError(XSearchMCPError):
    error_type = "BadRequestError"


class AuthenticationError(XSearchMCPError):
    error_type = "AuthenticationError"


class PermissionError(XSearchMCPError):  # noqa: A001 — 意図的に組み込み例外と同名
    error_type = "PermissionError"


class NotFoundError(XSearchMCPError):
    error_type = "NotFoundError"


class RateLimitError(XSearchMCPError):
    error_type = "RateLimitError"


class UpstreamError(XSearchMCPError):
    error_type = "UpstreamError"


class InvalidTweetIdError(XSearchMCPError):
    error_type = "InvalidTweetIdError"

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code="-")


class InvalidUsernameError(XSearchMCPError):
    error_type = "InvalidUsernameError"

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code="-")
