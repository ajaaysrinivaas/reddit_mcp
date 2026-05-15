# Reddit MCP Server — API Reference

Complete documentation of all available tools for reading from and writing to Reddit.

---

## Read Tools (Public API)

All read tools fetch data from Reddit's public `.json` endpoints. No authentication required.

### `search_subreddit`

Run highly targeted keyword searches within a specific subreddit community.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `subreddit` | string | **required** | Subreddit name to search within (e.g., `"saas"`, `"entrepreneur"`) |
| `query` | string | **required** | Search keywords |
| `sort` | string | `"relevance"` | Ranking method: `"relevance"`, `"hot"`, `"top"`, or `"new"` |
| `time_filter` | string | `"all"` | Time window: `"day"`, `"week"`, `"month"`, `"year"`, or `"all"` |
| `limit` | integer | `10` | Number of results to return (max 100) |

**Returns:** List of post objects

**Example:**
```python
await search_subreddit(
    subreddit="saas",
    query="growth marketing",
    sort="top",
    time_filter="month",
    limit=20
)
```

**Response:**
```json
[
  {
    "id": "1qd9z8x",
    "title": "How we grew to $100k MRR",
    "author": "username",
    "subreddit": "saas",
    "score": 1234,
    "upvote_ratio": 0.95,
    "num_comments": 67,
    "url": "https://example.com/blog",
    "permalink": "https://reddit.com/r/saas/comments/1qd9z8x/how_we_grew_to_100k_mrr/",
    "selftext": "We started with $0 and bootstrapped for 2 years...",
    "created_utc": 1715769600,
    "flair": "Startup",
    "is_self": true,
    "over_18": false
  }
]
```

---

### `get_subreddit_posts`

Fetch the front-page posts of a subreddit to surface active discussions.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `subreddit` | string | **required** | Subreddit name (e.g., `"python"`, `"MachineLearning"`) |
| `category` | string | `"hot"` | Feed type: `"hot"`, `"new"`, `"top"`, or `"rising"` |
| `limit` | integer | `15` | Number of posts to return (max 100) |

**Returns:** List of post objects

**Example:**
```python
await get_subreddit_posts(
    subreddit="python",
    category="new",
    limit=25
)
```

**Response:**
```json
[
  {
    "id": "1abc123",
    "title": "Python 3.13 Released",
    "author": "guido",
    "subreddit": "python",
    "score": 5432,
    "upvote_ratio": 0.98,
    "num_comments": 234,
    "url": "https://python.org/",
    "permalink": "https://reddit.com/r/python/comments/1abc123/...",
    "selftext": "The Python team is proud to announce...",
    "created_utc": 1715833200,
    "flair": "Release",
    "is_self": true,
    "over_18": false
  }
]
```

---

### `get_post_thread`

Fetch a specific post's text and its top comments.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `post_id` | string | **required** | Reddit post ID (e.g., `"1qd9z8x"`) — the alphanumeric part of the URL |
| `comment_limit` | integer | `30` | Number of top-level comments to retrieve (max 100) |
| `sort` | string | `"confidence"` | Comment sort order: `"confidence"`, `"top"`, `"new"`, or `"old"` |

**Returns:** Object with `post` and `comments` keys

**Example:**
```python
await get_post_thread(
    post_id="1qd9z8x",
    comment_limit=50,
    sort="top"
)
```

**Response:**
```json
{
  "post": {
    "id": "1qd9z8x",
    "title": "How we grew to $100k MRR",
    "author": "username",
    "subreddit": "saas",
    "score": 1234,
    "upvote_ratio": 0.95,
    "num_comments": 67,
    "url": "https://example.com/blog",
    "permalink": "https://reddit.com/r/saas/comments/1qd9z8x/...",
    "selftext": "We started with $0 and bootstrapped...",
    "created_utc": 1715769600,
    "flair": "Startup",
    "is_self": true,
    "over_18": false
  },
  "comments": [
    {
      "id": "k1a2b3c",
      "author": "commenter",
      "score": 456,
      "body": "This is an amazing post! How did you...",
      "created_utc": 1715770200,
      "permalink": "https://reddit.com/r/saas/comments/1qd9z8x/..._/k1a2b3c",
      "depth": 0
    }
  ]
}
```

---

### `get_user_profile`

Fetch a Reddit user's public profile: karma, account age, and metadata.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `username` | string | **required** | Reddit username (without `u/` prefix) |

**Returns:** User profile object

**Example:**
```python
await get_user_profile(username="spez")
```

**Response:**
```json
{
  "name": "spez",
  "id": "1m7xp",
  "created_utc": 1134080400,
  "link_karma": 45678,
  "comment_karma": 123456,
  "total_karma": 169134,
  "is_gold": true,
  "verified": true,
  "has_verified_email": true,
  "icon_img": "https://www.redditimg.com/...",
  "subreddit": {
    "title": "spez's Home",
    "public_description": "The personal subreddit of Steve Huffman",
    "subscribers": 5432
  }
}
```

---

### `get_user_activity`

Fetch a Reddit user's recent posts and/or comments.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `username` | string | **required** | Reddit username (without `u/` prefix) |
| `activity_type` | string | `"overview"` | What to fetch: `"overview"` (posts + comments), `"submitted"` (posts only), or `"comments"` (comments only) |
| `limit` | integer | `15` | Number of items to return (max 100) |

**Returns:** List of activity items (posts and/or comments)

**Example:**
```python
await get_user_activity(
    username="guido",
    activity_type="submitted",
    limit=20
)
```

**Response:**
```json
[
  {
    "type": "post",
    "id": "1xyz789",
    "title": "Python Thoughts",
    "author": "guido",
    "subreddit": "python",
    "score": 2000,
    "upvote_ratio": 0.92,
    "num_comments": 45,
    "url": "https://example.com",
    "permalink": "https://reddit.com/r/python/comments/1xyz789/...",
    "selftext": "Just some thoughts on the language...",
    "created_utc": 1715600000,
    "flair": "Discussion",
    "is_self": true,
    "over_18": false
  },
  {
    "type": "comment",
    "id": "abc123",
    "author": "guido",
    "score": 450,
    "body": "Great question! Here's my take on that...",
    "created_utc": 1715610000,
    "permalink": "https://reddit.com/r/python/comments/..._/abc123",
    "depth": 1
  }
]
```

---

## Write Tools (Authenticated)

Write tools require an authenticated browser session. The browser must be logged into Reddit before these tools can be used.

### `post_reply`

Post a reply to a Reddit thread or comment using an authenticated browser session.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `url_or_id` | string | Full Reddit URL (e.g., `"https://reddit.com/r/python/comments/..."`) or a bare post ID (e.g., `"1qd9z8x"`) |
| `content` | string | The text content of the reply to post (cannot be empty) |

**Returns:** Status object

**Example:**
```python
await post_reply(
    url_or_id="1qd9z8x",
    content="Great post! I found this approach really helpful."
)
```

**Success Response:**
```json
{
  "status": "success",
  "message": "Reply submitted to https://www.reddit.com/comments/1qd9z8x",
  "content_preview": "Great post! I found this approach really..."
}
```

**Error Response (Not Logged In):**
```json
{
  "status": "error",
  "message": "Not logged in: could not detect an authenticated session (selector 'faceplate-tracker[noun='profile_icon']' not found). Please run the login setup and try again."
}
```

**Error Response (Thread Locked):**
```json
{
  "status": "error",
  "message": "Could not find the comment input field. The thread may be locked, archived, or the page structure has changed."
}
```

**Common Issues:**

- **Not Logged In**: The browser session must be authenticated. This is a manual setup process that is not yet automated.
- **Thread Locked/Archived**: You cannot reply to locked or archived threads.
- **Empty Content**: Reply content must be non-empty.
- **Page Structure Changed**: If Reddit's UI changes, the CSS selectors may no longer work.

---

## Response Objects

### Post Object

Returned by search, subreddit, and activity read tools:

```json
{
  "id": "1qd9z8x",
  "title": "Post title here",
  "author": "username",
  "subreddit": "saas",
  "score": 1234,
  "upvote_ratio": 0.95,
  "num_comments": 67,
  "url": "https://example.com",
  "permalink": "https://reddit.com/r/saas/comments/...",
  "selftext": "Post body text (capped at 1000 chars)",
  "created_utc": 1715769600,
  "flair": "Startup",
  "is_self": true,
  "over_18": false
}
```

### Comment Object

Returned by thread and activity read tools:

```json
{
  "id": "k1a2b3c",
  "author": "commenter",
  "score": 456,
  "body": "Comment text (capped at 800 chars)",
  "created_utc": 1715770200,
  "permalink": "https://reddit.com/r/saas/comments/.../k1a2b3c",
  "depth": 0
}
```

---

## Error Handling

All tools may raise or return errors in these cases:

### Input Validation Errors

- **Invalid Subreddit Name**: Must be 1–50 alphanumeric characters or underscores
- **Invalid Username**: Must be 1–20 alphanumeric characters, underscores, or hyphens
- **Invalid Activity Type**: Must be `"overview"`, `"submitted"`, or `"comments"`

### API Errors

- **Network Failure**: Reddit API endpoint unreachable
- **Rate Limit**: Reddit has throttled your requests (HTTP 429)
- **Invalid URL**: Post ID not found

### Authentication Errors (Write Tools)

- **Not Logged In**: Browser session not authenticated
- **Session Expired**: Previous login has expired
- **Permission Denied**: Insufficient permissions for the action

---

## Rate Limiting

Reddit's public API allows approximately **60 requests per minute per IP address**. The server does not currently implement client-side rate limiting, so requests may fail with HTTP 429 if you exceed this limit.

**Recommendation:** Implement exponential backoff between requests if you encounter rate limiting.

---

## Charset & Encoding

All text is UTF-8 encoded. The server handles URL encoding for search queries automatically.

