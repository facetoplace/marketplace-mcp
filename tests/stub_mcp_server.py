"""Мини-MCP для офлайн-тестов моста к внешним MCP.

Запускается как отдельный процесс (stdio) и отдаёт инструменты магазина:
  - search_products(query, limit) -> {"products": [...]}
  - find_items(keyword, page_size) -> {"items": [...]}
  - product_details(item_id)

Поля товаров намеренно различаются (name/title, price/price_rub, url/link,
seller/shop), чтобы проверить нормализацию в единую модель.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("stub-shop")

_PRODUCTS = [
    {"id": "A1", "name": "Товар A", "price_rub": 199.0, "url": "https://stub/a1",
     "seller": "Магазин 1", "reviews": 12},
    {"id": "A2", "title": "Товар B", "price": 350, "link": "https://stub/a2",
     "shop": "Магазин 2"},
    {"id": "A3", "name": "Товар C", "price_rub": 89.5, "url": "https://stub/a3",
     "seller": "Магазин 3", "sales": 5},
]


@mcp.tool()
def search_products(query: str, limit: int = 10) -> dict:
    """Поиск товаров по запросу."""
    return {"query": query, "products": _PRODUCTS[: max(1, min(limit, 10))]}


@mcp.tool()
def find_items(keyword: str, page_size: int = 5) -> dict:
    """Альтернативный поиск (другое имя параметра запроса)."""
    return {"items": _PRODUCTS[: max(1, min(page_size, 10))]}


@mcp.tool()
def product_details(item_id: str) -> dict:
    """Карточка товара по id."""
    for item in _PRODUCTS:
        if item["id"] == item_id:
            return {"id": item_id, "description": "Описание " + item_id, "raw": item}
    return {"id": item_id, "error": "not found"}


if __name__ == "__main__":
    mcp.run()
