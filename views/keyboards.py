"""Клавиатуры бота."""

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

GENRES = {
    "Экшен": "action",
    "Приключения": "adventure",
    "RPG": "role-playing-games-rpg",
    "Шутер": "shooter",
    "Стратегия": "strategy",
    "Головоломка": "puzzle",
    "Инди": "indie",
    "Гонки": "racing",
}


def genres_keyboard() -> InlineKeyboardMarkup:
    """Создаёт клавиатуру с выбором жанра."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(text=name, callback_data=f"genre:{slug}")
        for name, slug in GENRES.items()
    ]
    keyboard.add(*buttons)
    return keyboard


def history_keyboard() -> InlineKeyboardMarkup:
    """Создаёт клавиатуру с выбором дня для истории."""
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton(text="Сегодня", callback_data="history:today"),
        InlineKeyboardButton(text="Вчера", callback_data="history:yesterday"),
    )
    keyboard.add(
        InlineKeyboardButton(text="Другая дата", callback_data="history:other")
    )
    return keyboard
