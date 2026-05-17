"""
Read Tools - Common utilities and parsers
"""

import logging
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

_LIMIT_MIN = 1
_LIMIT_MAX = 100
_SUBREDDIT_RE = re.compile(r"^[A-Za-z0-9_]{1,50}$")
_USERNAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,20}$")
_POST_ID_RE = re.compile(r"^[A-Za-z0-9]{3,20}$")

# ---------------------------------------------------------------------------
# Response parsers — strip raw Reddit JSON down to LLM-friendly summaries
# ---------------------------------------------------------------------------


def parse_post(post_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract key fields from a Reddit post's data dict."""
    return {
        "id": post_data.get("id"),
        "title": post_data.get("title"),
        "author": post_data.get("author"),
        "subreddit": post_data.get("subreddit"),
        "score": post_data.get("score"),
        "upvote_ratio": post_data.get("upvote_ratio"),
        "num_comments": post_data.get("num_comments"),
        "url": post_data.get("url"),
        "permalink": f"https://reddit.com{post_data.get('permalink', '')}",
        "selftext": (post_data.get("selftext") or "")[:1000],  # cap body at 1000 chars
        "created_utc": post_data.get("created_utc"),
        "flair": post_data.get("link_flair_text"),
        "is_self": post_data.get("is_self"),
        "over_18": post_data.get("over_18"),
    }


def parse_comment(comment_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract key fields from a Reddit comment's data dict."""
    return {
        "id": comment_data.get("id"),
        "author": comment_data.get("author"),
        "score": comment_data.get("score"),
        "body": (comment_data.get("body") or "")[:800],  # cap at 800 chars
        "created_utc": comment_data.get("created_utc"),
        "permalink": f"https://reddit.com{comment_data.get('permalink', '')}",
        "depth": comment_data.get("depth", 0),
    }


def parse_listing_posts(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse a standard Reddit listing response into a list of post summaries."""
    children = raw.get("data", {}).get("children", [])
    return [parse_post(c["data"]) for c in children if c.get("kind") == "t3"]


def parse_comments_thread(raw: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Parse the two-element list returned by /comments/{id}.json."""
    result: Dict[str, Any] = {"comments": []}

    # First element: the post listing
    if raw and len(raw) > 0:
        post_children = raw[0].get("data", {}).get("children", [])
        if post_children:
            result["post"] = parse_post(post_children[0]["data"])

    # Second element: the comment listing
    if len(raw) > 1:
        comment_children = raw[1].get("data", {}).get("children", [])
        result["comments"] = [
            parse_comment(c["data"])
            for c in comment_children
            if c.get("kind") == "t1"
        ]

    return result


def parse_user_listing(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse a user activity listing (overview/comments/submitted)."""
    children = raw.get("data", {}).get("children", [])
    results: List[Dict[str, Any]] = []
    for c in children:
        kind = c.get("kind")
        data = c.get("data", {})
        if kind == "t3":
            results.append({"type": "post", **parse_post(data)})
        elif kind == "t1":
            results.append({"type": "comment", **parse_comment(data)})
    return results


def validate_limit(limit: Any, field_name: str = "limit") -> int:
    """Validate a Reddit listing limit and return it unchanged."""
    if not isinstance(limit, int):
        raise ValueError(f"Invalid {field_name} {limit!r}. Must be an integer.")
    if not _LIMIT_MIN <= limit <= _LIMIT_MAX:
        raise ValueError(
            f"Invalid {field_name} {limit!r}. Must be between {_LIMIT_MIN} and {_LIMIT_MAX}."
        )
    return limit


def validate_subreddit_name(name: str) -> str:
    """Validate a subreddit name to prevent malformed or injected URLs."""
    if not _SUBREDDIT_RE.match(name):
        raise ValueError(
            f"Invalid subreddit name {name!r}. "
            "Must be 1-50 alphanumeric characters or underscores."
        )
    return name


def validate_username(name: str) -> str:
    """Validate a Reddit username to prevent malformed or injected URLs."""
    if not _USERNAME_RE.match(name):
        raise ValueError(
            f"Invalid username {name!r}. "
            "Must be 1-20 alphanumeric characters, underscores, or hyphens."
        )
    return name


def validate_post_id(post_id: str) -> str:
    """Validate a Reddit post ID to prevent malformed or injected URLs."""
    if not _POST_ID_RE.match(post_id):
        raise ValueError(
            f"Invalid post_id {post_id!r}. "
            "Must be 3-20 alphanumeric characters."
        )
    return post_id


def normalize_choice(value: Any, field_name: str, allowed: set[str]) -> str:
    """Normalize a string choice and validate it against an allowed set."""
    if not isinstance(value, str):
        raise ValueError(f"Invalid {field_name} {value!r}. Must be a string.")
    normalized = value.strip().lower()
    if normalized not in allowed:
        allowed_values = ", ".join(sorted(repr(v) for v in allowed))
        raise ValueError(
            f"Invalid {field_name} {value!r}. Must be one of {allowed_values}."
        )
    return normalized
