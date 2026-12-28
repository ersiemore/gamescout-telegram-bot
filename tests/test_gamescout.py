"""Проверки без Telegram, сетевых запросов и рабочей базы данных."""

import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch

from api.cheapshark import cheapest_deals
from database.history import get_history, save_request
from database.models import SearchRequest, User, db, init_db
from views.cards import deal_card, game_card, history_card

# Модулю RAWG достаточно заглушки вместо загрузки настроек из .env.
with patch.dict("sys.modules", config=SimpleNamespace(RAWG_API_KEY=None)):
    from api.rawg import parse_game, top_games


class GameScoutTests(unittest.TestCase):
    def test_game_without_optional_fields(self):
        game = parse_game(
            {"name": "Orbit", "slug": "orbit", "rating": 0, "genres": []}
        )
        text = game_card(game)
        self.assertIn("нет оценок", text)
        self.assertIn("дата неизвестна", text)
        self.assertIn("Жанры: не указаны", text)
        self.assertIn("https://rawg.io/games/orbit", text)

    @patch("requests.get")
    def test_top_games_by_genre_and_year(self, get):
        get.return_value.json.return_value = {"results": []}
        self.assertEqual(top_games("puzzle", 2024, 3), [])
        params = get.call_args.kwargs["params"]
        self.assertEqual(params["genres"], "puzzle")
        self.assertEqual(params["dates"], "2024-01-01,2024-12-31")
        self.assertEqual(params["ordering"], "-metacritic")
        self.assertEqual(params["page_size"], 3)

    @patch("requests.get")
    def test_deal_prices_and_link(self, get):
        get.return_value.json.return_value = [
            {
                "title": "Orbit",
                "salePrice": "1.5",
                "normalPrice": "6",
                "savings": "75.0",
                "dealID": "42",
            }
        ]
        (deal,) = cheapest_deals(1, 5, 1)
        text = deal_card(deal)
        self.assertIn("$1.50 вместо $6.00", text)
        self.assertIn("Скидка: 75%", text)
        self.assertIn("https://www.cheapshark.com/redirect?dealID=42", text)

    def test_history_card_without_results(self):
        text = history_card("12:00", "/game_search", "Orbit", [])
        self.assertIn("/game_search: Orbit", text)
        self.assertIn("Ничего не найдено.", text)


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(db.init, db.database)
        db.init(":memory:")
        self.addCleanup(db.close)
        init_db()

    def test_save_search_with_result(self):
        result = ("Orbit", "рейтинг 4.5", "https://example.org/orbit")
        save_request(1, "Игрок", "/game_search", "orbit", [result])
        request = SearchRequest.get()
        self.assertEqual(request.user.telegram_id, 1)
        self.assertEqual(request.query, "orbit")
        saved = request.results.get()
        self.assertEqual((saved.title, saved.details, saved.url), result)

    def test_history_by_user_and_day_newest_first(self):
        start = datetime(2024, 5, 1)
        first = User.create(telegram_id=1, name="Игрок")
        second = User.create(telegram_id=2, name="Игрок")
        for user, hour, query in [
            (first, -1, "вчера"),
            (first, 0, "полночь"),
            (second, 12, "чужой запрос"),
            (first, 23, "вечер"),
            (first, 24, "завтра"),
        ]:
            SearchRequest.create(
                user=user,
                command="/game_search",
                query=query,
                created_at=start + timedelta(hours=hour),
            )
        history = get_history(1, start.date())
        self.assertEqual([row.query for row in history], ["вечер", "полночь"])
