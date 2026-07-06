"""Crawling logic: category resolution and pagination over listing pages."""

import logging
import time

from .http import build_session, fetch
from .models import Book
from .parsers import parse_category_index, parse_listing_page

logger = logging.getLogger(__name__)

BASE_URL = "https://books.toscrape.com/"
DEFAULT_DELAY_SECONDS = 1.0


def list_categories() -> dict[str, str]:
    """Fetch the site homepage and return {category name: category URL}."""
    session = build_session()
    html = fetch(session, BASE_URL)
    return parse_category_index(html, BASE_URL)


def scrape_category(
    category: str,
    delay: float = DEFAULT_DELAY_SECONDS,
    max_pages: int | None = None,
) -> list[Book]:
    """Scrape every listing page of a category, following pagination politely."""
    session = build_session()
    categories = parse_category_index(fetch(session, BASE_URL), BASE_URL)

    url = categories.get(category.lower())
    if url is None:
        available = ", ".join(sorted(categories))
        raise ValueError(f"Unknown category {category!r}. Available: {available}")

    books: list[Book] = []
    page = 0
    next_url: str | None = url
    while next_url is not None:
        if max_pages is not None and page >= max_pages:
            logger.info("Stopping at --max-pages limit (%d)", max_pages)
            break
        page += 1
        time.sleep(delay)
        logger.info("Fetching page %d: %s", page, next_url)
        page_books, next_url = parse_listing_page(fetch(session, next_url), next_url)
        books.extend(page_books)

    logger.info("Scraped %d books from %d page(s)", len(books), page)
    return books
