"""Общие функции для обработчиков."""

from telebot.apihelper import ApiTelegramException
from telebot.types import Message

from api.models import Deal, Game
from database.history import save_request
from loader import bot
from views.cards import deal_card, game_card


def send_game(chat_id: int, game: Game) -> None:
    """Отправляет карточку игры с обложкой, если она есть."""
    text = game_card(game)
    if game.image_url:
        try:
            bot.send_photo(chat_id, game.image_url, caption=text)
            return
        except ApiTelegramException:
            pass
    bot.send_message(chat_id, text)


def send_deal(chat_id: int, deal: Deal) -> None:
    """Отправляет карточку скидки с картинкой, если она есть."""
    text = deal_card(deal)
    if deal.image_url:
        try:
            bot.send_photo(chat_id, deal.image_url, caption=text)
            return
        except ApiTelegramException:
            pass
    bot.send_message(chat_id, text)


def is_cancelled(message: Message) -> bool:
    """Прерывает диалог, если вместо ответа пришла команда или не текст."""
    if message.text and not message.text.startswith("/"):
        return False
    bot.send_message(message.chat.id, "Поиск отменён. Список команд: /help")
    return True


def game_to_result(game: Game) -> tuple[str, str, str]:
    """Готовит игру к сохранению в историю."""
    rating = f"рейтинг {game.rating}" if game.rating else "нет оценок"
    return game.name, rating, game.url


def deal_to_result(deal: Deal) -> tuple[str, str, str]:
    """Готовит скидку к сохранению в историю."""
    details = f"${deal.sale_price:.2f}, скидка {deal.savings:.0f}%"
    return deal.title, details, deal.url


def save_search(
    message: Message,
    command: str,
    query: str,
    results: list[tuple[str, str, str]],
) -> None:
    """Сохраняет запрос автора сообщения в историю."""
    save_request(
        message.from_user.id,
        message.from_user.first_name,
        command,
        query,
        results,
    )
