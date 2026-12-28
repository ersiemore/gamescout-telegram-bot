"""Обработчик команды /history."""

from datetime import date, datetime, timedelta

from telebot.types import CallbackQuery, Message

from database.history import get_history
from handlers.common import is_cancelled
from loader import bot
from views.cards import history_card
from views.keyboards import history_keyboard

DATE_FORMAT = "%d.%m.%Y"


@bot.message_handler(commands=["history"])
def ask_day(message: Message) -> None:
    """Предлагает выбрать день, за который показать историю."""
    bot.send_message(
        message.chat.id,
        "За какой день показать историю?",
        reply_markup=history_keyboard(),
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("history:"))
def choose_day(call: CallbackQuery) -> None:
    """Обрабатывает нажатие кнопки с днём."""
    bot.answer_callback_query(call.id)
    choice = call.data.removeprefix("history:")
    if choice == "other":
        bot.send_message(
            call.message.chat.id,
            "Введите дату в формате ДД.ММ.ГГГГ, например 28.12.2026:",
        )
        bot.register_next_step_handler(
            call.message, read_date, call.from_user.id
        )
        return
    day = date.today()
    if choice == "yesterday":
        day -= timedelta(days=1)
    show_history(call.message.chat.id, call.from_user.id, day)


def read_date(message: Message, user_id: int) -> None:
    """Проверяет введённую дату и показывает историю за неё."""
    if is_cancelled(message):
        return
    try:
        day = datetime.strptime(message.text.strip(), DATE_FORMAT).date()
    except ValueError:
        bot.send_message(
            message.chat.id,
            "Не понял дату. Нужен формат ДД.ММ.ГГГГ, попробуйте ещё раз:",
        )
        bot.register_next_step_handler(message, read_date, user_id)
        return
    if day > date.today():
        bot.send_message(
            message.chat.id, "Эта дата ещё не наступила. Введите другую:"
        )
        bot.register_next_step_handler(message, read_date, user_id)
        return
    show_history(message.chat.id, user_id, day)


def show_history(chat_id: int, user_id: int, day: date) -> None:
    """Отправляет запросы пользователя за день, каждый отдельным сообщением."""
    entries = get_history(user_id, day)
    if not entries:
        bot.send_message(
            chat_id, f"За {day.strftime(DATE_FORMAT)} запросов нет."
        )
        return
    bot.send_message(
        chat_id,
        f"История за {day.strftime(DATE_FORMAT)}, запросов: {len(entries)}",
    )
    for request in entries:
        results = [(r.title, r.details, r.url) for r in request.results]
        text = history_card(
            request.created_at.strftime("%H:%M"),
            request.command,
            request.query,
            results,
        )
        bot.send_message(chat_id, text, disable_web_page_preview=True)
