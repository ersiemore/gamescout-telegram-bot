"""Точка входа в приложение."""

import handlers
from database.models import init_db
from loader import bot

if __name__ == "__main__":
    init_db()
    bot.infinity_polling()
