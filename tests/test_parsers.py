"""Parser tests against real HTML fixtures committed in tests/fixtures/."""

from pathlib import Path

import pytest

from scraper.parsers import parse_category_index, parse_listing_page

FIXTURES = Path(__file__).parent / "fixtures"
BASE_URL = "https://books.toscrape.com/"
MYSTERY_PAGE_URL = "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"


@pytest.fixture()
def mystery_page() -> bytes:
    return (FIXTURES / "mystery-page-1.html").read_bytes()


@pytest.fixture()
def homepage() -> bytes:
    return (FIXTURES / "homepage.html").read_bytes()


def test_parse_listing_page_extracts_all_books(mystery_page: bytes) -> None:
    books, _ = parse_listing_page(mystery_page, MYSTERY_PAGE_URL)

    assert len(books) == 20
    first = books[0]
    assert first.title == "Sharp Objects"
    assert first.price == 47.82
    assert first.rating == 4
    assert first.availability == "In stock"
    assert first.url == "https://books.toscrape.com/catalogue/sharp-objects_997/index.html"


def test_parse_listing_page_finds_next_page(mystery_page: bytes) -> None:
    _, next_url = parse_listing_page(mystery_page, MYSTERY_PAGE_URL)

    assert next_url == "https://books.toscrape.com/catalogue/category/books/mystery_3/page-2.html"


def test_parse_category_index_maps_names_to_urls(homepage: bytes) -> None:
    categories = parse_category_index(homepage, BASE_URL)

    assert len(categories) == 50
    assert categories["travel"] == "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"
    assert "science fiction" in categories
