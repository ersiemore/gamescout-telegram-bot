"""Тексты карточек игр, скидок и истории."""

from api.models import Deal, Game


def game_card(game: Game) -> str:
    """Собирает текст карточки игры."""
    rating = f"{game.rating} / 5" if game.rating else "нет оценок"
    released = game.released or "дата неизвестна"
    genres = ", ".join(game.genres) if game.genres else "не указаны"

    lines = [
        game.name,
        f"Рейтинг: {rating}",
        f"Дата выхода: {released}",
        f"Жанры: {genres}",
        f"Подробнее на RAWG: {game.url}",
    ]
    return "\n".join(lines)


def deal_card(deal: Deal) -> str:
    """Собирает текст карточки скидки."""
    rating = deal.steam_rating or "нет оценок"
    lines = [
        deal.title,
        f"Цена: ${deal.sale_price:.2f} вместо ${deal.normal_price:.2f}",
        f"Скидка: {deal.savings:.0f}%",
        f"Оценка в Steam: {rating}",
        f"Купить: {deal.url}",
    ]
    return "\n".join(lines)


def history_card(
    time: str, command: str, query: str, results: list[tuple[str, str, str]]
) -> str:
    """Собирает текст одной записи истории.

    Каждый результат - кортеж (название, подробности, ссылка).
    """
    lines = [f"{time}  {command}: {query}"]
    if not results:
        lines.append("Ничего не найдено.")
    for number, (title, details, url) in enumerate(results, start=1):
        lines.append(f"{number}. {title} ({details})\n{url}")
    return "\n".join(lines)


if __name__ == "__main__":
    test_game = Game(
        name="Тест",
        rating=0.0,
        released=None,
        image_url=None,
        genres=[],
        url="https://rawg.io",
    )
    test_deal = Deal(
        title="Тест",
        sale_price=1.01,
        normal_price=2.99,
        savings=66.220736,
        steam_rating=None,
        image_url=None,
        url="https://www.cheapshark.com",
    )
    print(game_card(test_game))
    print(deal_card(test_deal))
    test_results = [("Portal", "рейтинг 4.48", "https://rawg.io/games/portal")]
    print(history_card("17:34", "/game_search", "portal", test_results))
