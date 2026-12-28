"""Сохранение и чтение истории запросов."""

from datetime import date, datetime, time, timedelta

from database.models import SearchRequest, SearchResult, User, db


def save_request(
    telegram_id: int,
    name: str,
    command: str,
    query: str,
    results: list[tuple[str, str, str]],
) -> None:
    """Сохраняет запрос пользователя и найденные результаты.

    Каждый результат - кортеж (название, подробности, ссылка).
    """
    with db.atomic():
        user, _ = User.get_or_create(
            telegram_id=telegram_id, defaults={"name": name}
        )
        request = SearchRequest.create(user=user, command=command, query=query)
        for title, details, url in results:
            SearchResult.create(
                request=request, title=title, details=details, url=url
            )


def get_history(telegram_id: int, day: date) -> list[SearchRequest]:
    """Возвращает запросы пользователя за указанный день, от новых к старым."""
    start = datetime.combine(day, time.min)
    end = start + timedelta(days=1)
    query = (
        SearchRequest.select()
        .join(User)
        .where(
            (User.telegram_id == telegram_id)
            & (SearchRequest.created_at >= start)
            & (SearchRequest.created_at < end)
        )
        .order_by(SearchRequest.created_at.desc())
    )
    return list(query)
