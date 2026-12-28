"""Клиент CheapShark: цены и скидки."""

import requests

from api.models import Deal

BASE_URL = "https://www.cheapshark.com/api/1.0"
USER_AGENT = "GameScoutBot/1.0 (+https://t.me/gamescout_search_bot)"


def parse_deal(item: dict) -> Deal:
    """Превращает одну скидку из ответа CheapShark в объект Deal."""
    return Deal(
        title=item["title"],
        sale_price=float(item["salePrice"]),
        normal_price=float(item["normalPrice"]),
        savings=float(item["savings"]),
        steam_rating=item.get("steamRatingText"),
        image_url=item.get("thumb"),
        url=f"https://www.cheapshark.com/redirect?dealID={item['dealID']}",
    )


def cheapest_deals(
    min_price: float, max_price: float, limit: int
) -> list[Deal]:
    """Возвращает самые дешёвые игры со скидкой в диапазоне цен в долларах."""
    response = requests.get(
        f"{BASE_URL}/deals",
        params={
            "lowerPrice": min_price,
            "upperPrice": max_price,
            "sortBy": "Price",
            "onSale": 1,
            "pageSize": limit,
        },
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    response.raise_for_status()
    return [parse_deal(item) for item in response.json()]


if __name__ == "__main__":
    for found in cheapest_deals(1, 5, 3):
        print(found)
