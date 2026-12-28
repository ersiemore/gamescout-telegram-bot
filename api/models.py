"""Объекты, которые клиенты API отдают остальному проекту."""

from dataclasses import dataclass


@dataclass
class Game:
    """Видеоигра, найденная через API."""

    name: str
    rating: float
    released: str | None
    image_url: str | None
    genres: list[str]
    url: str


@dataclass
class Deal:
    """Скидка на игру в цифровом магазине"""

    title: str
    sale_price: float
    normal_price: float
    savings: float
    steam_rating: str | None
    image_url: str | None
    url: str
