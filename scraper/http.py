"""HTTP layer: polite fetching with retries and exponential backoff."""

import logging
import time

import requests

logger = logging.getLogger(__name__)

USER_AGENT = "scrape-to-excel-demo/1.0 (portfolio demo; polite crawler)"
TIMEOUT_SECONDS = 15
MAX_RETRIES = 3
BACKOFF_BASE_SECONDS = 2.0


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    return session


def fetch(session: requests.Session, url: str) -> bytes:
    """GET a URL, retrying network errors and 5xx with exponential backoff.

    Client errors (4xx) are not retried. Returns the raw body so the HTML
    parser can honour the page's own charset declaration.
    """
    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=TIMEOUT_SECONDS)
            if response.status_code < 500:
                response.raise_for_status()
                return response.content
            last_error = requests.HTTPError(f"server error {response.status_code} for {url}")
        except (requests.ConnectionError, requests.Timeout) as error:
            last_error = error
        if attempt < MAX_RETRIES:
            wait = BACKOFF_BASE_SECONDS ** attempt
            logger.warning(
                "Fetch failed (attempt %d/%d), retrying in %.0fs: %s",
                attempt, MAX_RETRIES, wait, last_error,
            )
            time.sleep(wait)
    raise RuntimeError(f"Giving up on {url} after {MAX_RETRIES} attempts") from last_error
