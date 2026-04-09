# X Search MCP Server

English | [日本語](./README.ja.md)

Read-only MCP server for X (Twitter) API v2. This MVP currently provides 3 tools for recent post search, single post lookup, and user profile lookup.

## Features

- `search_recent_tweets`: Search posts from the last 7 days
- `get_tweet`: Get a single post by ID or URL
- `get_user_by_username`: Get a user profile by username

## Requirements

- Python 3.12+
- `uv`
- X API Bearer Token

## Setup

### 1. Get an X API Bearer Token

Create an app in the [X Developer Portal](https://developer.x.com/) and obtain a Bearer Token.

### 2. Configure Claude Desktop

Add the following to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "x-search": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/x-search-mcp", "run", "x-search-mcp"],
      "env": {
        "X_BEARER_TOKEN": "AAAAAAAAAAAAAAAAAAAAAA..."
      }
    }
  }
}
```

### 3. Environment variable

Set `X_BEARER_TOKEN` using `.env.example` as a reference.

```env
X_BEARER_TOKEN=your_bearer_token_here
```

## Tools

### `search_recent_tweets`

Search posts from the last 7 days.

| Argument | Type | Default | Description |
|---|---|---|---|
| `query` | `str` | required | Search query using X API v2 operators |
| `max_results` | `int` | `20` | Number of results (`10-100`) |
| `start_time` | `str` | `None` | Start time in ISO 8601 UTC, for example `2026-04-01T00:00:00Z` |
| `end_time` | `str` | `None` | End time in ISO 8601 UTC |

### `get_tweet`

Get a single post by ID or URL.

| Argument | Type | Description |
|---|---|---|
| `tweet_id_or_url` | `str` | Post ID or URL (`x.com`, `twitter.com`, `mobile.x.com`, `mobile.twitter.com`) |

### `get_user_by_username`

Get a user profile by username.

| Argument | Type | Description |
|---|---|---|
| `username` | `str` | Username with or without leading `@` |

## Development

```bash
uv sync
uv run pytest -v
```
