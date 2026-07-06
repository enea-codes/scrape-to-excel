"""HTML parsing: turns raw pages into Book records. No network access here."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from .models import Book

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_category_index(html: bytes | str, base_url: str) -> dict[str, str]:
    """Map category names (lowercase) to absolute category URLs from the sidebar."""
    soup = BeautifulSoup(html, "html.parser")
    categories: dict[str, str] = {}
    sidebar = soup.select("div.side_categories ul.nav-list ul a")
    for anchor in sidebar:
        name = anchor.get_text(strip=True).lower()
        categories[name] = urljoin(base_url, str(anchor["href"]))
    return categories


def parse_listing_page(html: bytes | str, page_url: str) -> tuple[list[Book], str | None]:
    """Extract all books from a listing page and the URL of the next page, if any."""
    soup = BeautifulSoup(html, "html.parser")
    books = [_parse_book(article, page_url) for article in soup.select("article.product_pod")]

    next_link = soup.select_one("li.next > a")
    next_url = urljoin(page_url, str(next_link["href"])) if next_link else None
    return books, next_url


def _parse_book(article: Tag, page_url: str) -> Book:
    anchor = article.select_one("h3 > a")
    if anchor is None:
        raise ValueError("product card without a title link")

    price_text = article.select_one("p.price_color").get_text(strip=True)
    availability = article.select_one("p.instock.availability").get_text(strip=True)
    rating_classes = article.select_one("p.star-rating")["class"]
    rating_word = next(c for c in rating_classes if c in RATING_WORDS)

    return Book(
        title=str(anchor["title"]),
        price=_parse_price(price_text),
        rating=RATING_WORDS[rating_word],
        availability=availability,
        url=urljoin(page_url, str(anchor["href"])),
    )


def _parse_price(text: str) -> float:
    """'£51.77' -> 51.77 (tolerates any currency symbol or stray characters)."""
    cleaned = re.sub(r"[^0-9.]", "", text)
    return float(cleaned)
