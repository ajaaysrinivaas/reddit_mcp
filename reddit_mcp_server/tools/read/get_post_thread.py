"""
Read Tool: get_post_thread

Fetch a specific post's text and its top comments.
"""

import logging
from typing import Any, Dict, List

from reddit_mcp_server.http_client import reddit_http
from .common import (
    normalize_choice,
    parse_comments_thread,
    validate_limit,
    validate_post_id,
)

logger = logging.getLogger(__name__)


async def get_post_thread(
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
        
    Returns:
        Dict with post and comments data
    """
    validate_post_id(post_id)
    comment_limit = validate_limit(comment_limit, "comment_limit")
    sort = normalize_choice(sort, "sort", {"confidence", "top", "new", "old"})
    url = f"https://www.reddit.com/comments/{post_id}.json?limit={comment_limit}&sort={sort}"
    raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
    # /comments returns a list of two listings, not a dict
    if isinstance(raw, list):
        return parse_comments_thread(raw)  # type: ignore
    return {"comments": []}
