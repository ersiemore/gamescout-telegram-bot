"""Клиент RAWG: поиск игр."""

import requests

from api.models import Game
from config import RAWG_API_KEY

BASE_URL = "https://api.rawg.io/api"


def parse_game(item: dict) -> Game:
    """Превращает одну игру из ответа RAWG в объект Game."""
    return Game(
        name=item["name"],
        rating=item["rating"],
        released=item.get("released"),
        image_url=item.get("background_image"),
        genres=[genre["name"] for genre in item["genres"]],
        url=f"https://rawg.io/games/{item['slug']}",
    )


def search_games(query: str, limit: int) -> list[Game]:
    """Ищет игры по названию и возвращает не больше limit штук."""
    response = requests.get(
        f"{BASE_URL}/games",
        params={"key": RAWG_API_KEY, "search": query, "page_size": limit},
        timeout=10,
    )
    response.raise_for_status()
    return [parse_game(item) for item in response.json()["results"]]


def top_games(genre: str, year: int, limit: int) -> list[Game]:
    """Возвращает лучшие игры жанра за год по оценке критиков."""
    response = requests.get(
        f"{BASE_URL}/games",
        params={
            "key": RAWG_API_KEY,
            "genres": genre,
            "dates": f"{year}-01-01,{year}-12-31",
            "ordering": "-metacritic",
            "page_size": limit,
        },
        timeout=10,
    )
    response.raise_for_status()
    return [parse_game(item) for item in response.json()["results"]]


if __name__ == "__main__":
    for found in top_games("action", 2020, 3):
        print(found)
