"""Обработчик команд /help и /start."""

from telebot.types import Message

from loader import bot

HELP_TEXT = """Привет! Я GameScout, помогаю искать видеоигры.

Что я умею:
/hello_world - поздороваться
/help - показать эту справку
/game_search - найти игру по названию
/top_games - лучшие игры по жанру и году
/low_price - самые дешёвые игры со скидкой
/history - история ваших запросов
"""


@bot.message_handler(commands=["help", "start"])
def send_help(message: Message) -> None:
    """Отправляет список команд бота."""
    bot.send_message(message.chat.id, HELP_TEXT)
