"""Command line interface: python -m scraper --category travel --output xlsx"""

import argparse
import logging
import sys
from pathlib import Path

from .crawler import DEFAULT_DELAY_SECONDS, list_categories, scrape_category
from .exporters import EXPORTERS

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m scraper",
        description="Scrape a books.toscrape.com category into clean Excel, CSV or JSON.",
    )
    parser.add_argument("--category", help='category to scrape, e.g. "travel" or "science fiction"')
    parser.add_argument(
        "--output",
        choices=[*EXPORTERS, "all"],
        default="xlsx",
        help="output format (default: xlsx)",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=Path("output"),
        help="destination folder (default: ./output)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=DEFAULT_DELAY_SECONDS,
        help="seconds to wait between requests (default: %(default)s)",
    )
    parser.add_argument("--max-pages", type=int, help="stop after N listing pages")
    parser.add_argument("--list-categories", action="store_true", help="print available categories and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = build_parser().parse_args(argv)

    if args.list_categories:
        for name in sorted(list_categories()):
            print(name)
        return 0

    if not args.category:
        build_parser().error("--category is required (or use --list-categories)")

    try:
        books = scrape_category(args.category, delay=args.delay, max_pages=args.max_pages)
    except (ValueError, RuntimeError) as error:
        logger.error("%s", error)
        return 1

    if not books:
        logger.error("No books found for category %r", args.category)
        return 1

    args.dest.mkdir(parents=True, exist_ok=True)
    slug = args.category.lower().replace(" ", "-")
    formats = list(EXPORTERS) if args.output == "all" else [args.output]
    for fmt in formats:
        EXPORTERS[fmt](books, args.dest / f"books-{slug}.{fmt}")

    logger.info("Done: %d books exported (%s)", len(books), ", ".join(formats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
