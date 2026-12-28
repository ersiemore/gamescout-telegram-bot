"""Обработчик команды /top_games."""

from datetime import date

import requests
from telebot.types import CallbackQuery, Message

from api.rawg import top_games
from handlers.common import (
    game_to_result,
    is_cancelled,
    save_search,
    send_game,
)
from loader import bot
from views.keyboards import genres_keyboard

MAX_RESULTS = 10
MIN_YEAR = 1970


@bot.message_handler(commands=["top_games"])
def ask_genre(message: Message) -> None:
    """Показывает кнопки с жанрами."""
    bot.send_message(
        message.chat.id, "Выберите жанр:", reply_markup=genres_keyboard()
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("genre:"))
def ask_year(call: CallbackQuery) -> None:
    """Запоминает жанр и спрашивает год."""
    bot.answer_callback_query(call.id)
    genre = call.data.removeprefix("genre:")
    bot.send_message(call.message.chat.id, "За какой год показать игры?")
    bot.register_next_step_handler(call.message, ask_limit, genre)


def ask_limit(message: Message, genre: str) -> None:
    """Проверяет год и спрашивает количество."""
    if is_cancelled(message):
        return
    text = message.text.strip()
    current_year = date.today().year
    if not text.isdigit() or not MIN_YEAR <= int(text) <= current_year:
        bot.send_message(
            message.chat.id,
            f"Нужен год от {MIN_YEAR} до {current_year}. Попробуйте ещё раз:",
        )
        bot.register_next_step_handler(message, ask_limit, genre)
        return
    bot.send_message(
        message.chat.id, f"Сколько игр показать? Число от 1 до {MAX_RESULTS}:"
    )
    bot.register_next_step_handler(message, show_results, genre, int(text))


def show_results(message: Message, genre: str, year: int) -> None:
    """Проверяет количество, ищет игры и отправляет карточки."""
    if is_cancelled(message):
        return
    text = message.text.strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_RESULTS:
        bot.send_message(
            message.chat.id,
            f"Нужно число от 1 до {MAX_RESULTS}. Попробуйте ещё раз:",
        )
        bot.register_next_step_handler(message, show_results, genre, year)
        return

    try:
        games = top_games(genre, year, int(text))
    except requests.RequestException:
        bot.send_message(
            message.chat.id, "Не удалось связаться с RAWG. Попробуйте позже."
        )
        return

    save_search(
        message,
        "/top_games",
        f"{genre}, {year}",
        [game_to_result(g) for g in games],
    )

    if not games:
        bot.send_message(
            message.chat.id, f"За {year} год игр этого жанра не нашлось."
        )
        return

    for game in games:
        send_game(message.chat.id, game)
