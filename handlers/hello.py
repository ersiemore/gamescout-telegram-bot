"""Обработчик команды /hello_world и текста «Привет»."""

from telebot.types import Message

from loader import bot


@bot.message_handler(
    func=lambda message: message.text.strip().lower() == "привет"
)
@bot.message_handler(commands=["hello_world", "hello"])
def hello(message: Message) -> None:
    """Здоровается с пользователем по имени."""
    bot.send_message(
        message.chat.id, f"Привет, {message.from_user.first_name}!"
    )
