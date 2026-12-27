"""Создаёт урезанные офлайн-фикстуры из сохранённых ответов сайтов.

Запуск: python3 tests/build_fixtures.py <promo.json> <category.html>
Берёт первые две игры из ответа поиска и первые пять лотов раздела.
Хранятся только сокращённые копии, полные ответы в проект не кладутся.
"""

import json
import sys
from pathlib import Path

from selectolax.lexbor import LexborHTMLParser

FIXTURES = Path(__file__).parent / "fixtures"


def build_promo(promo_json: str) -> None:
    html = json.loads(Path(promo_json).read_text(encoding="utf-8"))["html"]
    tree = LexborHTMLParser(html)
    blocks = tree.css("div.promo-game-item")
    for block in blocks[2:]:
        block.decompose()
    (FIXTURES / "funpay_promo_steam.html").write_text(tree.html, encoding="utf-8")


def build_category(category_html: str) -> None:
    html = Path(category_html).read_text(encoding="utf-8", errors="replace")
    tree = LexborHTMLParser(html)
    table = tree.css_first("div.tc")
    rows = table.css("a.tc-item")
    for row in rows[5:]:
        row.decompose()
    (FIXTURES / "funpay_category_5offers.html").write_text(table.html, encoding="utf-8")


if __name__ == "__main__":
    FIXTURES.mkdir(parents=True, exist_ok=True)
    build_promo(sys.argv[1])
    build_category(sys.argv[2])
    print("ok")
