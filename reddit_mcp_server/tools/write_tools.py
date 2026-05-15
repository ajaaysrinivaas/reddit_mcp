"""
Reddit MCP Server — Write Tools (Playwright-backed)

Requires a logged-in browser session. Run `reddit-mcp-server --login`
(future CLI flag) to authenticate and persist session cookies before
using any write tool.
"""

import logging
from typing import Any, Dict

from fastmcp import FastMCP
from patchright.async_api import TimeoutError as PlaywrightTimeoutError

from reddit_mcp_server.drivers.browser import browser_driver

logger = logging.getLogger(__name__)

# Selector that is present on every page when the user IS logged in.
# The shreddit profile icon tracker only renders for authenticated users.
_LOGGED_IN_SELECTOR = "faceplate-tracker[noun='profile_icon']"

# Selector for the reply textarea on Reddit's shreddit frontend
_REPLY_INPUT_SELECTOR = "shreddit-async-input div[contenteditable='true']"
_REPLY_SUBMIT_SELECTOR = "button[slot='submit-button']"


def register_write_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def post_reply(  # pyright: ignore[reportUnusedFunction]
        url_or_id: str,
        content: str,
    ) -> Dict[str, Any]:
        """
        Post a reply to a Reddit thread or comment using an authenticated browser session.

        The browser must already be authenticated. If the session has expired,
        this tool will fail immediately with a descriptive error rather than
        waiting for a timeout.

        Args:
            url_or_id: Full Reddit URL or a bare post/comment ID (e.g. "1qd9z8x")
            content: The text content of the reply to post
        """
        if not content.strip():
            return {"status": "error", "message": "Reply content cannot be empty."}

        page = await browser_driver.get_page()
        if page is None:
            return {
                "status": "error",
                "message": "Failed to initialize browser. Please ensure Playwright is installed.",
            }

        # Build full URL if only an ID was provided
        if url_or_id.startswith("http"):
            url = url_or_id
        else:
            url = f"https://www.reddit.com/comments/{url_or_id}"

        logger.info("Navigating to %s", url)
        await page.goto(url, wait_until="domcontentloaded")

        # ----------------------------------------------------------------
        # Auth check: look for the positive logged-in signal immediately.
        # Reddit's shreddit frontend renders a profile icon tracker only
        # for authenticated users. This is faster and more reliable than
        # looking for a login button (which may not render in all states).
        # ----------------------------------------------------------------
        try:
            await page.wait_for_selector(_LOGGED_IN_SELECTOR, timeout=3000)
        except PlaywrightTimeoutError:
            return {
                "status": "error",
                "message": (
                    "Not logged in: could not detect an authenticated session "
                    f"(selector '{_LOGGED_IN_SELECTOR}' not found). "
                    "Please run the login setup and try again."
                ),
            }

        # ----------------------------------------------------------------
        # Find and fill the reply input
        # ----------------------------------------------------------------
        try:
            reply_box = await page.wait_for_selector(_REPLY_INPUT_SELECTOR, timeout=8000)
        except PlaywrightTimeoutError:
            return {
                "status": "error",
                "message": (
                    "Could not find the comment input field. "
                    "The thread may be locked, archived, or the page structure has changed."
                ),
            }

        assert reply_box is not None  # wait_for_selector raises TimeoutError if not found
        await reply_box.click()
        await reply_box.fill(content)
        logger.info("Filled reply box with %d characters", len(content))

        # Submit the reply
        try:
            submit_btn = await page.wait_for_selector(_REPLY_SUBMIT_SELECTOR, timeout=4000)
        except PlaywrightTimeoutError:
            return {
                "status": "error",
                "message": "Found the reply box but could not find the submit button.",
            }

        assert submit_btn is not None  # wait_for_selector raises TimeoutError if not found
        await submit_btn.click()
        logger.info("Clicked submit button")

        # Brief confirmation wait
        try:
            # Wait for the input to disappear (submission success indicator)
            await page.wait_for_selector(
                _REPLY_INPUT_SELECTOR, state="hidden", timeout=6000
            )
        except PlaywrightTimeoutError:
            # Non-fatal — reply may have gone through anyway
            logger.warning("Submit confirmation timed out; reply may still have posted.")

        return {
            "status": "success",
            "message": f"Reply submitted to {url}",
            "content_preview": content[:100] + ("..." if len(content) > 100 else ""),
        }
