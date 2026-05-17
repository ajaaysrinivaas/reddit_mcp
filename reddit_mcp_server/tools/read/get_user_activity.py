"""
Read Tool: get_user_activity

Fetch a Reddit user's recent posts and comments.
"""

import logging
from typing import Any, Dict, List

from reddit_mcp_server.http_client import reddit_http
from .common import (
    normalize_choice,
    parse_user_listing,
    validate_limit,
    validate_username,
)

logger = logging.getLogger(__name__)


async def get_user_activity(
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
        
    Returns:
        List of user activity items (posts and/or comments)
    """
    validate_username(username)
    activity_type = normalize_choice(
        activity_type,
        "activity_type",
        {"overview", "submitted", "comments"},
    )
    limit = validate_limit(limit)
    url = f"https://www.reddit.com/user/{username}/{activity_type}.json?limit={limit}"
    raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
    if isinstance(raw, dict):
        return parse_user_listing(raw)
    return []
