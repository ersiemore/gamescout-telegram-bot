"""Таблицы базы данных на Peewee."""

from datetime import datetime

from peewee import (
    CharField,
    DateTimeField,
    ForeignKeyField,
    IntegerField,
    Model,
    SqliteDatabase,
)

db = SqliteDatabase("gamescout.db")


class BaseModel(Model):
    """Общая настройка: все таблицы хранятся в одной базе."""

    class Meta:
        database = db


class User(BaseModel):
    """Пользователь бота"""

    telegram_id = IntegerField(unique=True)
    name = CharField()


class SearchRequest(BaseModel):
    """Один поисковой запрос пользователя"""

    user = ForeignKeyField(User, backref="requests")
    command = CharField()
    query = CharField()
    created_at = DateTimeField(default=datetime.now)


class SearchResult(BaseModel):
    """Одна найденная игра или скидка в ответе на запрос"""

    request = ForeignKeyField(SearchRequest, backref="results")
    title = CharField()
    details = CharField()
    url = CharField()


def init_db() -> None:
    """Создает таблицы если их еще нет"""

    db.connect(reuse_if_open=True)
    db.create_tables([User, SearchRequest, SearchResult])
