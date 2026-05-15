"""
Reddit MCP Server — Read Tools

All tools hit Reddit's public .json endpoints via the shared aiohttp client.
Responses are parsed down to only the fields an LLM needs, preventing
context-window token explosion from Reddit's verbose raw JSON.
"""

import logging
import re
from typing import Any, Dict, List
from urllib.parse import quote_plus

from fastmcp import FastMCP

from reddit_mcp_server.http_client import reddit_http

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

_SUBREDDIT_RE = re.compile(r"^[A-Za-z0-9_]{1,50}$")
_USERNAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,20}$")


def _validate_subreddit(name: str) -> str:
    """Raise ValueError for invalid subreddit names to prevent URL injection."""
    if not _SUBREDDIT_RE.match(name):
        raise ValueError(
            f"Invalid subreddit name {name!r}. "
            "Must be 1-50 alphanumeric characters or underscores."
        )
    return name


def _validate_username(name: str) -> str:
    """Raise ValueError for invalid Reddit usernames to prevent URL injection."""
    if not _USERNAME_RE.match(name):
        raise ValueError(
            f"Invalid username {name!r}. "
            "Must be 1-20 alphanumeric characters, underscores, or hyphens."
        )
    return name


# ---------------------------------------------------------------------------
# Response parsers — strip raw Reddit JSON down to LLM-friendly summaries
# ---------------------------------------------------------------------------

def _parse_post(post_data: Dict[str, Any]) -> Dict[str, Any]:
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


def _parse_comment(comment_data: Dict[str, Any]) -> Dict[str, Any]:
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


def _parse_listing_posts(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse a standard Reddit listing response into a list of post summaries."""
    children = raw.get("data", {}).get("children", [])
    return [_parse_post(c["data"]) for c in children if c.get("kind") == "t3"]


def _parse_comments_thread(raw: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Parse the two-element list returned by /comments/{id}.json."""
    result: Dict[str, Any] = {}

    # First element: the post listing
    if raw and len(raw) > 0:
        post_children = raw[0].get("data", {}).get("children", [])
        if post_children:
            result["post"] = _parse_post(post_children[0]["data"])

    # Second element: the comment listing
    if len(raw) > 1:
        comment_children = raw[1].get("data", {}).get("children", [])
        result["comments"] = [
            _parse_comment(c["data"])
            for c in comment_children
            if c.get("kind") == "t1"
        ]

    return result


def _parse_user_listing(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse a user activity listing (overview/comments/submitted)."""
    children = raw.get("data", {}).get("children", [])
    results: List[Dict[str, Any]] = []
    for c in children:
        kind = c.get("kind")
        data = c.get("data", {})
        if kind == "t3":
            results.append({"type": "post", **_parse_post(data)})
        elif kind == "t1":
            results.append({"type": "comment", **_parse_comment(data)})
    return results


# ---------------------------------------------------------------------------
# Tool registration
# ---------------------------------------------------------------------------

def register_read_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def search_subreddit(  # pyright: ignore[reportUnusedFunction]
        subreddit: str,
        query: str,
        sort: str = "relevance",
        time_filter: str = "all",
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Run highly targeted keyword searches within a specific subreddit community.

        Args:
            subreddit: The subreddit name to search within (e.g. "saas", "entrepreneur")
            query: Search keywords
            sort: Ranking — "relevance", "hot", "top", or "new"
            time_filter: Time window — "day", "week", "month", "year", or "all"
            limit: Number of results to return (max 100)
        """
        _validate_subreddit(subreddit)
        encoded_query = quote_plus(query)
        url = (
            f"https://www.reddit.com/r/{subreddit}/search.json"
            f"?q={encoded_query}&restrict_sr=1&sort={sort}&t={time_filter}&limit={limit}"
        )
        raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
        if isinstance(raw, dict):
            return _parse_listing_posts(raw)
        return []

    @mcp.tool()
    async def get_subreddit_posts(  # pyright: ignore[reportUnusedFunction]
        subreddit: str,
        category: str = "hot",
        limit: int = 15,
    ) -> List[Dict[str, Any]]:
        """
        Fetch the front-page posts of a subreddit to surface active discussions.

        Args:
            subreddit: The subreddit name (e.g. "python", "MachineLearning")
            category: Feed type — "hot", "new", "top", or "rising"
            limit: Number of posts to return (max 100)
        """
        _validate_subreddit(subreddit)
        url = f"https://www.reddit.com/r/{subreddit}/{category}.json?limit={limit}"
        raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
        if isinstance(raw, dict):
            return _parse_listing_posts(raw)
        return []

    @mcp.tool()
    async def get_post_thread(  # pyright: ignore[reportUnusedFunction]
        post_id: str,
        comment_limit: int = 30,
        sort: str = "confidence",
    ) -> Dict[str, Any]:
        """
        Fetch a specific post's text and its top comments.

        Args:
            post_id: Reddit post ID (e.g. "1qd9z8x") — the alphanumeric part of the URL
            comment_limit: Number of top-level comments to retrieve
            sort: Comment sort order — "confidence", "top", "new", or "old"
        """
        url = f"https://www.reddit.com/comments/{post_id}.json?limit={comment_limit}&sort={sort}"
        raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
        # /comments returns a list of two listings, not a dict
        if isinstance(raw, list):
            return _parse_comments_thread(raw)  # type: ignore
        return {}

    @mcp.tool()
    async def get_user_profile(  # pyright: ignore[reportUnusedFunction]
        username: str,
    ) -> Dict[str, Any]:
        """
        Fetch a Reddit user's public profile: karma, account age, and metadata.

        Args:
            username: The Reddit username (without u/ prefix)
        """
        _validate_username(username)
        url = f"https://www.reddit.com/user/{username}/about.json"
        raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
        if not isinstance(raw, dict):
            return {}
        data = raw.get("data", {})
        return {
            "name": data.get("name"),
            "id": data.get("id"),
            "created_utc": data.get("created_utc"),
            "link_karma": data.get("link_karma"),
            "comment_karma": data.get("comment_karma"),
            "total_karma": data.get("total_karma"),
            "is_gold": data.get("is_gold"),
            "verified": data.get("verified"),
            "has_verified_email": data.get("has_verified_email"),
            "icon_img": data.get("icon_img"),
            "subreddit": {
                "title": data.get("subreddit", {}).get("title"),
                "public_description": data.get("subreddit", {}).get("public_description"),
                "subscribers": data.get("subreddit", {}).get("subscribers"),
            },
        }

    @mcp.tool()
    async def get_user_activity(  # pyright: ignore[reportUnusedFunction]
        username: str,
        activity_type: str = "overview",
        limit: int = 15,
    ) -> List[Dict[str, Any]]:
        """
        Fetch a Reddit user's recent posts and/or comments.

        Args:
            username: The Reddit username (without u/ prefix)
            activity_type: What to fetch — "overview" (posts + comments), "submitted" (posts only), or "comments" (comments only)
            limit: Number of items to return (max 100)
        """
        _validate_username(username)
        if activity_type not in {"overview", "submitted", "comments"}:
            raise ValueError(
                f"Invalid activity_type {activity_type!r}. "
                "Must be 'overview', 'submitted', or 'comments'."
            )
        url = f"https://www.reddit.com/user/{username}/{activity_type}.json?limit={limit}"
        raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
        if isinstance(raw, dict):
            return _parse_user_listing(raw)
        return []
