"""
Read Tool: get_user_profile

Fetch a Reddit user's public profile information.
"""

import logging
from typing import Any, Dict, List

from reddit_mcp_server.http_client import reddit_http
from .common import validate_username

logger = logging.getLogger(__name__)


async def get_user_profile(
    username: str,
) -> Dict[str, Any]:
    """
    Fetch a Reddit user's public profile: karma, account age, and metadata.
    
    Args:
        username: The Reddit username (without u/ prefix)
        
    Returns:
        Dict with user profile information
    """
    validate_username(username)
    url = f"https://www.reddit.com/user/{username}/about.json"
    raw: Dict[str, Any] | List[Any] = await reddit_http.fetch_json(url)
    if not isinstance(raw, dict):
        return {}
    data: Dict[str, Any] = raw.get("data", {})
    subreddit: Dict[str, Any] = data.get("subreddit") or {}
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
            "title": subreddit.get("title"),
            "public_description": subreddit.get("public_description"),
            "subscribers": subreddit.get("subscribers"),
        },
    }
