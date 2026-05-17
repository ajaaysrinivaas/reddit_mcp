"""
Read Tool: get_subreddit_posts

Fetch the front-page posts of a subreddit.
"""

import logging
from typing import Any, Dict, List

from reddit_mcp_server.http_client import reddit_http
from .common import (
    normalize_choice,
    parse_listing_posts,
    validate_limit,
    validate_subreddit_name,
)

logger = logging.getLogger(__name__)


async def get_subreddit_posts(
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
        
    Returns:
        List of parsed post summaries
    """
    validate_subreddit_name(subreddit)
    category = normalize_choice(category, "category", {"hot", "new", "top", "rising"})
    limit = validate_limit(limit)
    url = f"https://www.reddit.com/r/{subreddit}/{category}.json?limit={limit}"
    raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
    if isinstance(raw, dict):
        return parse_listing_posts(raw)
    return []
