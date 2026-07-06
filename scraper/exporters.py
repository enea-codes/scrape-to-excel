"""Exporters: write Book records to formatted Excel, CSV or JSON files."""

import csv
import json
import logging
from dataclasses import asdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import Book

logger = logging.getLogger(__name__)

HEADERS = ["Title", "Price (GBP)", "Rating (1-5)", "Availability", "Product URL"]

HEADER_FILL = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")
MAX_COLUMN_WIDTH = 70


def to_xlsx(books: list[Book], path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Books"

    sheet.append(HEADERS)
    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="center")
    sheet.row_dimensions[1].height = 22

    for book in books:
        sheet.append([book.title, book.price, book.rating, book.availability, book.url])

    for row in sheet.iter_rows(min_row=2, min_col=2, max_col=2):
        row[0].number_format = "#,##0.00"

    _autosize_columns(sheet)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    workbook.save(path)
    logger.info("Wrote %d rows to %s", len(books), path)


def to_csv(books: list[Book], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(Book.field_names())
        for book in books:
            writer.writerow([book.title, book.price, book.rating, book.availability, book.url])
    logger.info("Wrote %d rows to %s", len(books), path)


def to_json(books: list[Book], path: Path) -> None:
    payload = [asdict(book) for book in books]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Wrote %d records to %s", len(books), path)


EXPORTERS = {"xlsx": to_xlsx, "csv": to_csv, "json": to_json}


def _autosize_columns(sheet) -> None:
    for column_index, header in enumerate(HEADERS, start=1):
        letter = get_column_letter(column_index)
        longest = max(
            (len(str(cell.value)) for cell in sheet[letter] if cell.value is not None),
            default=len(header),
        )
        sheet.column_dimensions[letter].width = min(longest + 3, MAX_COLUMN_WIDTH)
