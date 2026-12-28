"""Обработчик команды /game_search."""

import requests
from telebot.types import Message

from api.rawg import search_games
from handlers.common import (
    game_to_result,
    is_cancelled,
    save_search,
    send_game,
)
from loader import bot

MAX_RESULTS = 10


@bot.message_handler(commands=["game_search"])
def ask_name(message: Message) -> None:
    """Спрашивает название игры."""
    bot.send_message(message.chat.id, "Введите название игры:")
    bot.register_next_step_handler(message, ask_limit)


def ask_limit(message: Message) -> None:
    """Запоминает название и спрашивает количество результатов."""
    if is_cancelled(message):
        return
    query = message.text.strip()
    bot.send_message(
        message.chat.id, f"Сколько игр показать? Число от 1 до {MAX_RESULTS}:"
    )
    bot.register_next_step_handler(message, show_results, query)


def show_results(message: Message, query: str) -> None:
    """Проверяет количество, ищет игры и отправляет карточки."""
    if is_cancelled(message):
        return
    text = message.text.strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_RESULTS:
        bot.send_message(
            message.chat.id,
            f"Нужно число от 1 до {MAX_RESULTS}. Попробуйте ещё раз:",
        )
        bot.register_next_step_handler(message, show_results, query)
        return

    try:
        games = search_games(query, int(text))
    except requests.RequestException:
        bot.send_message(
            message.chat.id, "Не удалось связаться с RAWG. Попробуйте позже."
        )
        return

    save_search(
        message, "/game_search", query, [game_to_result(g) for g in games]
    )

    if not games:
        bot.send_message(
            message.chat.id, f"По запросу «{query}» ничего не найдено."
        )
        return

    for game in games:
        send_game(message.chat.id, game)
