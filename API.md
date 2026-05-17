# Reddit MCP Server - API Reference

This repository currently exposes read-only Reddit tools backed by public JSON endpoints.

## Tool Names

The registered MCP tool names are:

- `search_subreddit`
- `get_subreddit_posts`
- `get_post_thread`
- `get_user_profile`
- `get_user_activity`

## Shared Validation

The server validates inputs before calling Reddit:

- subreddit names: 1-50 alphanumeric characters or underscores
- usernames: 1-20 alphanumeric characters, underscores, or hyphens
- post IDs: 3-20 alphanumeric characters
- limits: integers from 1 to 100
- choice fields: case-insensitive, normalized to lowercase

Long post bodies are truncated to 1000 characters and long comment bodies are truncated to 800 characters.

---

## `search_subreddit`

Search for posts within a specific subreddit.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `subreddit` | string | required | Subreddit name |
| `query` | string | required | Search keywords |
| `sort` | string | `"relevance"` | One of `"relevance"`, `"hot"`, `"top"`, `"new"` |
| `time_filter` | string | `"all"` | One of `"day"`, `"week"`, `"month"`, `"year"`, `"all"` |
| `limit` | integer | `10` | Number of results, 1-100 |

### Returns

Array of post objects.

### Example

```python
await search_subreddit(
    subreddit="saas",
    query="growth marketing",
    sort="top",
    time_filter="month",
    limit=20,
)
```

---

## `get_subreddit_posts`

Fetch the front-page posts of a subreddit.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `subreddit` | string | required | Subreddit name |
| `category` | string | `"hot"` | One of `"hot"`, `"new"`, `"top"`, `"rising"` |
| `limit` | integer | `15` | Number of results, 1-100 |

### Returns

Array of post objects.

### Example

```python
await get_subreddit_posts(
    subreddit="python",
    category="new",
    limit=25,
)
```

---

## `get_post_thread`

Fetch a post and its top-level comments.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `post_id` | string | required | Reddit post ID |
| `comment_limit` | integer | `30` | Number of comments, 1-100 |
| `sort` | string | `"confidence"` | One of `"confidence"`, `"top"`, `"new"`, `"old"` |

### Returns

Object with:

- `post`: parsed post object, or omitted if unavailable
- `comments`: array of parsed comment objects

### Example

```python
await get_post_thread(
    post_id="1qd9z8x",
    comment_limit=50,
    sort="top",
)
```

---

## `get_user_profile`

Fetch a user's public profile metadata.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `username` | string | required | Reddit username without `u/` |

### Returns

Profile object with:

- `name`
- `id`
- `created_utc`
- `link_karma`
- `comment_karma`
- `total_karma`
- `is_gold`
- `verified`
- `has_verified_email`
- `icon_img`
- `subreddit`

### Example

```python
await get_user_profile(username="spez")
```

---

## `get_user_activity`

Fetch a user's recent posts and/or comments.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `username` | string | required | Reddit username without `u/` |
| `activity_type` | string | `"overview"` | One of `"overview"`, `"submitted"`, `"comments"` |
| `limit` | integer | `15` | Number of results, 1-100 |

### Returns

Array of activity items. Each item includes a `type` field:

- `"post"` for submissions
- `"comment"` for comments

### Example

```python
await get_user_activity(
    username="guido",
    activity_type="submitted",
    limit=20,
)
```

---

## Response Shapes

### Post Object

```json
{
  "id": "1qd9z8x",
  "title": "Post title",
  "author": "username",
  "subreddit": "saas",
  "score": 1234,
  "upvote_ratio": 0.95,
  "num_comments": 67,
  "url": "https://example.com",
  "permalink": "https://reddit.com/r/saas/comments/1qd9z8x/...",
  "selftext": "Post body text",
  "created_utc": 1715769600,
  "flair": "Startup",
  "is_self": true,
  "over_18": false
}
```

### Comment Object

```json
{
  "id": "k1a2b3c",
  "author": "commenter",
  "score": 456,
  "body": "Comment text",
  "created_utc": 1715770200,
  "permalink": "https://reddit.com/r/saas/comments/1qd9z8x/.../k1a2b3c",
  "depth": 0
}
```

### User Activity Item

```json
{
  "type": "post",
  "id": "1xyz789",
  "title": "Python Thoughts",
  "author": "guido",
  "subreddit": "python"
}
```

## Error Conditions

The tools raise `ValueError` for invalid input and bubble up `aiohttp` errors for HTTP failures, including timeouts and 429 responses.

Typical validation failures:

- invalid subreddit name
- invalid username
- invalid post ID
- invalid `limit`
- invalid choice value for `sort`, `category`, `time_filter`, or `activity_type`

## Implementation Notes

- The server uses a single shared `aiohttp.ClientSession`.
- User-Agent headers rotate per request.
- Responses are trimmed to keep them compact for LLM usage.
