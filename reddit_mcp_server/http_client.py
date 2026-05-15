"""
Shared async HTTP client for unauthenticated Reddit JSON endpoint access.

Rotates User-Agent per request and enforces a 15-second total timeout
to prevent hanging on slow or rate-limited responses.
"""

import logging
import random
from typing import Any, Dict, List, Optional, Union

import aiohttp

logger = logging.getLogger(__name__)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]

# 15-second total timeout — generous enough for Reddit, tight enough to not hang
_DEFAULT_TIMEOUT = aiohttp.ClientTimeout(total=15)


class RedditHTTPClient:
    def __init__(self) -> None:
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Return the shared session, creating it if needed."""
        if self._session is None or self._session.closed:
            # Minimal base headers; User-Agent is rotated per request
            self._session = aiohttp.ClientSession(
                headers={"Accept": "application/json"},
                timeout=_DEFAULT_TIMEOUT,
            )
        return self._session

    async def close(self) -> None:
        """Gracefully close the underlying session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def fetch_json(self, url: str) -> Union[Dict[str, Any], List[Any]]:
        """
        Fetch JSON from a URL, rotating User-Agent on every call.

        Raises:
            aiohttp.ClientResponseError: On non-2xx HTTP responses.
            aiohttp.ServerTimeoutError: When the request exceeds 15 seconds.
        """
        session = await self._get_session()
        # Rotate User-Agent per request, not per session
        headers = {"User-Agent": random.choice(USER_AGENTS)}
        try:
            async with session.get(url, headers=headers) as response:
                response.raise_for_status()
                return await response.json(content_type=None)
        except aiohttp.ClientResponseError as e:
            logger.error("HTTP %d fetching %s: %s", e.status, url, e.message)
            raise
        except aiohttp.ServerTimeoutError:
            logger.error("Timeout fetching %s (exceeded 15s)", url)
            raise
        except Exception as e:
            logger.error("Unexpected error fetching %s: %s", url, e)
            raise


# Global singleton — created at module import, closed in server lifespan
reddit_http = RedditHTTPClient()
