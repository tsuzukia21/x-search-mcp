# X Search MCP Server

[English](./README.md) | 日本語

X (Twitter) API v2 を使った読み取り専用の MCP サーバーです。MVP として、直近7日検索、単体ポスト取得、ユーザープロフィール取得の 3 ツールだけを提供します。

## 機能

- `search_recent_tweets`: 直近7日間の投稿検索
- `get_tweet`: 投稿 ID または URL から単体取得
- `get_user_by_username`: username からプロフィール取得

## 動作要件

- Python 3.12+
- `uv`
- X API Bearer Token

## セットアップ

### 1. X API Bearer Token の取得

[X Developer Portal](https://developer.x.com/) でアプリを作成し、Bearer Token を取得します。

### 2. Claude Desktop の設定

`claude_desktop_config.json` に以下を追加します。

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

### 3. 環境変数

`.env.example` を参考に `X_BEARER_TOKEN` を設定します。

```env
X_BEARER_TOKEN=your_bearer_token_here
```

## 提供ツール

### `search_recent_tweets`

直近7日間の投稿を検索します。

| 引数 | 型 | デフォルト | 説明 |
|---|---|---|---|
| `query` | `str` | 必須 | X API v2 演算子対応の検索クエリ |
| `max_results` | `int` | `20` | 取得件数 (`10-100`) |
| `start_time` | `str` | `None` | 開始時刻。ISO 8601 UTC。例: `2026-04-01T00:00:00Z` |
| `end_time` | `str` | `None` | 終了時刻。ISO 8601 UTC |

### `get_tweet`

投稿 ID または URL から単体取得します。

| 引数 | 型 | 説明 |
|---|---|---|
| `tweet_id_or_url` | `str` | 投稿 ID または URL (`x.com`, `twitter.com`, `mobile.x.com`, `mobile.twitter.com`) |

### `get_user_by_username`

username からプロフィールを取得します。

| 引数 | 型 | 説明 |
|---|---|---|
| `username` | `str` | `@` 付き/無し両対応 |

## 開発

```bash
uv sync
uv run pytest -v
```
