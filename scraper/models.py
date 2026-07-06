"""Data model shared by parsers and exporters."""

from dataclasses import dataclass, fields


@dataclass(frozen=True)
class Book:
    title: str
    price: float
    rating: int
    availability: str
    url: str

    @classmethod
    def field_names(cls) -> list[str]:
        return [f.name for f in fields(cls)]
