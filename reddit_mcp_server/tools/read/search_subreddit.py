"""
Read Tool: search_subreddit

Search for posts in a subreddit by keywords.
"""

import logging
from typing import Any, Dict, List
from urllib.parse import quote_plus

from reddit_mcp_server.http_client import reddit_http
from .common import (
    normalize_choice,
    parse_listing_posts,
    validate_limit,
    validate_subreddit_name,
)

logger = logging.getLogger(__name__)


async def search_subreddit(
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
        
    Returns:
        List of parsed post summaries
    """
    validate_subreddit_name(subreddit)
    sort = normalize_choice(sort, "sort", {"relevance", "hot", "top", "new"})
    time_filter = normalize_choice(time_filter, "time_filter", {"day", "week", "month", "year", "all"})
    limit = validate_limit(limit)
    encoded_query = quote_plus(query)
    url = (
        f"https://www.reddit.com/r/{subreddit}/search.json"
        f"?q={encoded_query}&restrict_sr=1&sort={sort}&t={time_filter}&limit={limit}"
    )
    raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
    if isinstance(raw, dict):
        return parse_listing_posts(raw)
    return []
