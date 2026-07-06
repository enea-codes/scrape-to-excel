# scrape-to-excel

A small, production-style Python scraper that turns a website into clean, ready-to-use data — formatted Excel, CSV or JSON.

![Formatted Excel output](docs/screenshot-excel.png)

It scrapes [books.toscrape.com](https://books.toscrape.com/) — a public sandbox site built for scraping demos — and exports every book in a category, with pagination, retries and polite rate limiting handled for you.

**Don't want to run anything?** Open the ready-made files in [`samples/`](samples/) to see exactly what the output looks like.

## What this demonstrates

- Scraping with **automatic pagination** across all pages of a category
- **Retries with exponential backoff** and a polite, configurable delay between requests
- Clean separation of concerns: HTTP layer / parsing / export / CLI
- **Formatted Excel output** (styled header, auto-sized columns, frozen header row, filters) — not a raw dump
- Type-hinted, logged, tested code (pytest with offline HTML fixtures)

## Quickstart

```bash
git clone https://github.com/enea-codes/scrape-to-excel.git
cd scrape-to-excel
pip install -r requirements.txt
python -m scraper --category travel --output xlsx
```

The file lands in `output/books-travel.xlsx`. More options:

```bash
python -m scraper --list-categories                  # see what you can scrape
python -m scraper --category mystery --output all    # xlsx + csv + json
python -m scraper --category fiction --max-pages 2 --delay 2
```

## Project structure

```
scraper/
  cli.py        command line interface
  crawler.py    category resolution + pagination
  http.py       fetching, retries, backoff
  parsers.py    HTML -> Book records (no network access)
  exporters.py  Book records -> xlsx / csv / json
  models.py     the Book dataclass
tests/          pytest suite with committed HTML fixtures
samples/        real output files, committed so you can inspect them
```

## How this maps to your project

The target here is a demo site, but the pattern is exactly what a real job needs:

- **Pagination** — the same approach works on any listing site: e-commerce, directories, job boards, real estate
- **Polite scraping** — rate limiting and retries keep the scraper reliable and respectful of the target site
- **Clean export** — deduplicated, validated, consistently formatted data in the format you actually use

Fair-play policy: public data only — no login-protected pages, no personal data, no CAPTCHA bypassing.

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

---

### 🛠️ Need something like this?
This repo is a small demo of what I deliver. I build custom versions on Fiverr →
**[fiverr.com/enea_codes](https://www.fiverr.com/enea_codes)**
