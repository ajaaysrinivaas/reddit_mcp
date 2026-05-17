"""
Read Tools - Tools for fetching Reddit data
"""

import logging
from fastmcp import FastMCP

from .search_subreddit import search_subreddit as search_subreddit_impl
from .get_subreddit_posts import get_subreddit_posts as get_subreddit_posts_impl
from .get_post_thread import get_post_thread as get_post_thread_impl
from .get_user_profile import get_user_profile as get_user_profile_impl
from .get_user_activity import get_user_activity as get_user_activity_impl

logger = logging.getLogger(__name__)


def register_read_tools(mcp: FastMCP) -> None:
    """Register all read tools with the MCP server"""
    
    @mcp.tool()
    async def search_subreddit(  # pyright: ignore[reportUnusedFunction]
        subreddit: str,
        query: str,
        sort: str = "relevance",
        time_filter: str = "all",
        limit: int = 10,
    ):
        """
        Run highly targeted keyword searches within a specific subreddit community.

        Args:
            subreddit: The subreddit name to search within (e.g. "saas", "entrepreneur")
            query: Search keywords
            sort: Ranking — "relevance", "hot", "top", or "new"
            time_filter: Time window — "day", "week", "month", "year", or "all"
            limit: Number of results to return (max 100)
        """
        return await search_subreddit_impl(subreddit, query, sort, time_filter, limit)

    @mcp.tool()
    async def get_subreddit_posts(  # pyright: ignore[reportUnusedFunction]
        subreddit: str,
        category: str = "hot",
        limit: int = 15,
    ):
        """
        Fetch the front-page posts of a subreddit to surface active discussions.

        Args:
            subreddit: The subreddit name (e.g. "python", "MachineLearning")
            category: Feed type — "hot", "new", "top", or "rising"
            limit: Number of posts to return (max 100)
        """
        return await get_subreddit_posts_impl(subreddit, category, limit)

    @mcp.tool()
    async def get_post_thread(  # pyright: ignore[reportUnusedFunction]
        post_id: str,
        comment_limit: int = 30,
        sort: str = "confidence",
    ):
        """
        Fetch a specific post's text and its top comments.

        Args:
            post_id: Reddit post ID (e.g. "1qd9z8x") — the alphanumeric part of the URL
            comment_limit: Number of top-level comments to retrieve
            sort: Comment sort order — "confidence", "top", "new", or "old"
        """
        return await get_post_thread_impl(post_id, comment_limit, sort)

    @mcp.tool()
    async def get_user_profile(  # pyright: ignore[reportUnusedFunction]
        username: str,
    ):
        """
        Fetch a Reddit user's public profile: karma, account age, and metadata.

        Args:
            username: The Reddit username (without u/ prefix)
        """
        return await get_user_profile_impl(username)

    @mcp.tool()
    async def get_user_activity(  # pyright: ignore[reportUnusedFunction]
        username: str,
        activity_type: str = "overview",
        limit: int = 15,
    ):
        """
        Fetch a Reddit user's recent posts and/or comments.

        Args:
            username: The Reddit username (without u/ prefix)
            activity_type: What to fetch — "overview" (posts + comments), "submitted" (posts only), or "comments" (comments only)
            limit: Number of items to return (max 100)
        """
        return await get_user_activity_impl(username, activity_type, limit)
    
    logger.info("✅ Registered read tools (5 tools: search_subreddit, get_subreddit_posts, get_post_thread, get_user_profile, get_user_activity)")
