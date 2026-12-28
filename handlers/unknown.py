"""Ответ на неизвестные команды и текст."""

from telebot.types import Message

from loader import bot


@bot.message_handler(func=lambda message: True)
def handle_unknown(message: Message) -> None:
    """Сообщает, что команда не распознана, и советует /help."""
    bot.reply_to(
        message, "Бот не понял ваше сообщение, список команд есть в /help"
    )
