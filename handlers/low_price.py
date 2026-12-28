"""Обработчик команды /low_price."""

import requests
from telebot.types import Message

from api.cheapshark import cheapest_deals
from handlers.common import (
    deal_to_result,
    is_cancelled,
    save_search,
    send_deal,
)
from loader import bot

MAX_RESULTS = 10


def parse_price(text: str) -> float | None:
    """Превращает текст в неотрицательную цену или возвращает None."""
    try:
        price = float(text.strip().replace(",", "."))
    except ValueError:
        return None
    return price if price >= 0 else None


@bot.message_handler(commands=["low_price"])
def ask_min_price(message: Message) -> None:
    """Спрашивает минимальную цену."""
    bot.send_message(
        message.chat.id, "Минимальная цена в долларах, например 0 или 1.5:"
    )
    bot.register_next_step_handler(message, ask_max_price)


def ask_max_price(message: Message) -> None:
    """Проверяет минимальную цену и спрашивает максимальную."""
    if is_cancelled(message):
        return
    min_price = parse_price(message.text)
    if min_price is None:
        bot.send_message(
            message.chat.id, "Нужно число не меньше 0. Попробуйте ещё раз:"
        )
        bot.register_next_step_handler(message, ask_max_price)
        return
    bot.send_message(message.chat.id, "Максимальная цена в долларах:")
    bot.register_next_step_handler(message, ask_limit, min_price)


def ask_limit(message: Message, min_price: float) -> None:
    """Проверяет максимальную цену и спрашивает количество."""
    if is_cancelled(message):
        return
    max_price = parse_price(message.text)
    if max_price is None or max_price < min_price:
        bot.send_message(
            message.chat.id,
            f"Нужно число не меньше {min_price:g}. Попробуйте ещё раз:",
        )
        bot.register_next_step_handler(message, ask_limit, min_price)
        return
    bot.send_message(
        message.chat.id, f"Сколько игр показать? Число от 1 до {MAX_RESULTS}:"
    )
    bot.register_next_step_handler(message, show_results, min_price, max_price)


def show_results(message: Message, min_price: float, max_price: float) -> None:
    """Проверяет количество, ищет скидки и отправляет карточки."""
    if is_cancelled(message):
        return
    text = message.text.strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_RESULTS:
        bot.send_message(
            message.chat.id,
            f"Нужно число от 1 до {MAX_RESULTS}. Попробуйте ещё раз:",
        )
        bot.register_next_step_handler(
            message, show_results, min_price, max_price
        )
        return

    try:
        deals = cheapest_deals(min_price, max_price, int(text))
    except requests.RequestException:
        bot.send_message(
            message.chat.id,
            "Не удалось связаться с CheapShark. Попробуйте позже.",
        )
        return

    save_search(
        message,
        "/low_price",
        f"${min_price:g} - ${max_price:g}",
        [deal_to_result(d) for d in deals],
    )

    if not deals:
        bot.send_message(
            message.chat.id,
            f"Скидок от ${min_price:g} до ${max_price:g} не нашлось.",
        )
        return

    for deal in deals:
        send_deal(message.chat.id, deal)
