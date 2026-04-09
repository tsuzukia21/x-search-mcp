"""例外クラスのテスト。"""

from x_search_mcp.errors import (
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InvalidTweetIdError,
    InvalidUsernameError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    UpstreamError,
    XSearchMCPError,
)


def test_base_error_format():
    e = XSearchMCPError("something broke", status_code=500)
    assert str(e) == "[XSearchMCPError] status=500: something broke"


def test_configuration_error():
    e = ConfigurationError("token missing")
    assert str(e) == "[ConfigurationError] status=-: token missing"


def test_bad_request_error():
    e = BadRequestError("invalid query", status_code=400)
    assert str(e) == "[BadRequestError] status=400: invalid query"


def test_authentication_error():
    e = AuthenticationError("bad token", status_code=401)
    assert str(e) == "[AuthenticationError] status=401: bad token"


def test_permission_error():
    e = PermissionError("forbidden", status_code=403)
    assert str(e) == "[PermissionError] status=403: forbidden"


def test_not_found_error():
    e = NotFoundError("tweet not found", status_code=404)
    assert str(e) == "[NotFoundError] status=404: tweet not found"


def test_rate_limit_error():
    e = RateLimitError("rate limited", status_code=429)
    assert str(e) == "[RateLimitError] status=429: rate limited"


def test_upstream_error():
    e = UpstreamError("server error", status_code=500)
    assert str(e) == "[UpstreamError] status=500: server error"


def test_invalid_tweet_id_error():
    e = InvalidTweetIdError("bad id")
    assert str(e) == "[InvalidTweetIdError] status=-: bad id"


def test_invalid_username_error():
    e = InvalidUsernameError("bad user")
    assert str(e) == "[InvalidUsernameError] status=-: bad user"


def test_local_validation_uses_dash_status():
    e = BadRequestError("range error", status_code="-")
    assert "status=-" in str(e)


def test_inheritance():
    assert issubclass(ConfigurationError, XSearchMCPError)
    assert issubclass(BadRequestError, XSearchMCPError)
    assert issubclass(InvalidTweetIdError, XSearchMCPError)
    assert issubclass(InvalidUsernameError, XSearchMCPError)
