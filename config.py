"""Загрузка настроек бота из файла .env."""

import os

from dotenv import load_dotenv

load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit(
        "Токен не найден: создайте файл .env по образцу "
        ".env.example и укажите BOT_TOKEN"
    )

RAWG_API_KEY = os.getenv("RAWG_API_KEY")
if not RAWG_API_KEY:
    raise SystemExit(
        "Ключ RAWG не найден: создайте файл .env по образцу "
        ".env.example и укажите RAWG_API_KEY"
    )
