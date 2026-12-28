"""MCP-сервер (stdio): поиск на plati.market и FunPay, сравнение и отбор лучших.

Инструменты:
- search_plati(query, max_pages, months, enrich)
- plati_period_offers(query, months, max_pages, enrich)
- search_funpay(query, max_categories, limit, contains, months, sort)
- compare_offers(query, limit, max_pages, max_categories, months, exclude_noise)
- funpay_lot_details(offer_id, reviews_limit)
- plati_lot_details(item_id, reviews_limit, reviews_page)
- plati_lot_options(item_id)  # все вложенные опции/варианты с итоговой ценой в ₽
- get_lot_details(platform, lot_id, reviews_limit)
- funpay_categories(query, limit)
- funpay_category_lots(category_id, limit, contains, months, sort)
- plati_categories(query, limit)
- plati_category_lots(game_id, id_c, page, rows)
- get_categories(platform, query, limit)
- get_category_lots(platform, category_id, limit, contains, id_c, page, months, sort)
- funpay_chips_categories(query, limit)
- funpay_chips_lots(chip_id, server, limit)
- funpay_gold(server, chip_id, query, limit)
- list_platforms(include_external)  # встроенные + внешние MCP
- platform_info(platform)           # описание площадки для агента
- external_servers(check)           # внешние MCP из config/external_servers.json
- external_tools(server_id)         # инструменты внешнего MCP
- search_marketplace(query, platforms, limit)   # единый поиск
- compare_marketplace(query, platforms, limit)  # единое сравнение

В stdio-режиме в stdout нельзя печатать ничего, кроме протокола: логи идут в stderr.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import asdict
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from . import compare, external, funpay, plati, regions, registry
from .providers import japan, world
from .terms import sort_offers, title_has_months

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("marketplace_mcp")

CACHE_DIR = Path(__file__).resolve().parents[2] / ".cache" / "funpay"
MIN_QUERY = 3

# Подсказка агенту, возвращается вместе с результатами поиска/сравнения.
AGENT_NOTE = (
    "Важно: разные продавцы могут скрывать в описаниях лотов разные детали, из-за чего "
    "можно купить не то, что ожидается. Обязательно сравните описания нескольких лотов "
    "(funpay_lot_details / plati_lot_details / get_lot_details) и найдите то, о чём одни "
    "продавцы открыто пишут, а другие постыдно не указывают — на это стоит обратить внимание "
    "перед выбором лота."
)

mcp = FastMCP("marketplace-mcp")
_funpay_http: funpay.UrllibHttp | None = None


def _http() -> funpay.UrllibHttp:
    global _funpay_http
    if _funpay_http is None:
        _funpay_http = funpay.UrllibHttp()
    return _funpay_http


def _check_query(query: str) -> str | None:
    q = (query or "").strip()
    if len(q) < MIN_QUERY:
        return f"Запрос слишком короткий: нужно минимум {MIN_QUERY} символа."
    return None


def _period_offer_dict(po: plati.PlatiPeriodOffer) -> dict:
    return {
        "id": po.offer.id,
        "title": po.offer.name,
        "seller": po.offer.seller_name,
        "url": po.offer.url,
        "base_price_rub": po.offer.price_rub,
        "period_price_rub": po.period_price_rub,
        "months": po.months,
        "period_label": po.period_label,
    }


def _plati_period_offers(query: str, months: float | int, max_pages: int, enrich: int,
                         nearest: bool = False) -> dict:
    err = _check_query(query)
    if err:
        return {"error": err, "offers": []}
    max_pages = max(1, min(int(max_pages), 10))
    enrich = max(1, min(int(enrich), 60))
    try:
        found = plati.search_period_offers(query, months, max_pages=max_pages, enrich=enrich,
                                           nearest=bool(nearest))
    except (OSError, ValueError) as exc:
        return {"error": f"Не удалось получить данные plati: {exc}", "offers": []}
    return {
        "platform": "plati",
        "query": query,
        "months": float(months),
        "enriched": enrich,
        "count": len(found),
        "note": "Цена — за указанный срок; товары без такого срока пропущены.",
        "agent_note": AGENT_NOTE,
        "offers": [_period_offer_dict(po) for po in found],
    }


@mcp.tool()
def search_plati(query: str, max_pages: int = 2,
                 months: float | None = None, enrich: int = 25,
                 nearest: bool = False) -> dict:
    """Ищет предложения на plati.market. max_pages: до 100 результатов на страницу.

    months — если задан срок в месяцах (1/3/6/12/24), поиск возвращает цену именно
    этого срока (по опциям товара), а не базовую «initial». enrich — сколько первых
    товаров обогащать опциями (дороже, но точнее). nearest — брать ближайший срок,
    если точного нет.
    """
    if months is not None:
        return _plati_period_offers(query, months, max_pages, enrich, nearest)
    err = _check_query(query)
    if err:
        return {"error": err, "offers": []}
    max_pages = max(1, min(int(max_pages), 10))
    offers = list(plati.iter_offers(query, max_pages=max_pages))
    return {"platform": "plati", "count": len(offers), "agent_note": AGENT_NOTE,
            "offers": [asdict(o) for o in offers]}


@mcp.tool()
def plati_period_offers(query: str, months: float = 12, max_pages: int = 1,
                        enrich: int = 25, nearest: bool = False) -> dict:
    """Цены plati за конкретный срок подписки (1/3/6/12/24 мес), дешёвые первыми.

    Поиск plati показывает базовую цену (часто «новый аккаунт»), поэтому для каждого
    товара (не более enrich) подтягиваются опции и берётся цена нужного срока.
    Товары без такого срока пропускаются; nearest=True берёт ближайший срок.
    """
    return _plati_period_offers(query, months, max_pages, enrich, nearest)


@mcp.tool()
def search_funpay(query: str, max_categories: int = 3, limit: int = 50,
                  contains: str | None = None, months: float | None = None,
                  sort: str = "price") -> dict:
    """Ищет лоты на FunPay: разделы по названию игры, затем все лоты разделов.

    limit: сколько лотов вернуть. contains: текстовый фильтр по названию лота.
    months: оставить только лоты с указанным сроком (1/3/6/12/24 мес).
    sort: "price" — дешёвые первыми, "price_desc" — дорогие первыми.
    Запрос должен совпадать с названием игры на FunPay.
    """
    err = _check_query(query)
    if err:
        return {"error": err, "offers": []}
    max_categories = max(1, min(int(max_categories), 5))
    limit = max(1, min(int(limit), 200))
    try:
        offers = funpay.search_offers(query, _http(), cache_dir=CACHE_DIR,
                                      max_categories=max_categories, contains=contains)
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc), "offers": []}
    total = len(offers)
    if months is not None:
        offers = [o for o in offers if title_has_months(o.title, months)]
    offers = sort_offers(offers, sort)
    return {"platform": "funpay", "total": total, "matched": len(offers),
            "returned": min(limit, len(offers)), "agent_note": AGENT_NOTE,
            "offers": [asdict(o) for o in offers[:limit]]}


@mcp.tool()
def compare_offers(query: str, limit: int = 10, max_pages: int = 2,
                   max_categories: int = 3, months: float | None = None,
                   exclude_noise: bool = True) -> dict:
    """Ищет на обеих площадках и возвращает лучшие предложения по баллу (цена в ₽ и доверие).

    months — оставить только лоты с указанным сроком (1/3/6/12/24 мес).
    exclude_noise — отбросить накрутки/услуги («прослушивания», «подписчики» и т. п.).
    """
    err = _check_query(query)
    if err:
        return {"error": err, "best": []}
    limit = max(1, min(int(limit), 50))
    plati_offers = list(plati.iter_offers(query, max_pages=max(1, min(int(max_pages), 10))))
    notes: list[str] = []
    try:
        funpay_offers = funpay.search_offers(query, _http(), cache_dir=CACHE_DIR,
                                             max_categories=max(1, min(int(max_categories), 5)))
    except funpay.FunPayRateLimited as exc:
        funpay_offers = []
        notes.append(f"FunPay пропущен: {exc}")
    merged = compare.merge(funpay_offers, plati_offers)
    noise = 0
    if exclude_noise:
        before = len(merged)
        merged = [o for o in merged if not compare.is_noise(o.title)]
        noise = before - len(merged)
    best = compare.rank(merged, limit=limit, months=months)
    priced = sum(1 for o in merged if o.price_rub)
    notes.append(f"Найдено: plati {len(plati_offers)}, FunPay {len(funpay_offers)}; "
                 f"с ценой в ₽: {priced}. Без цены в ₽ ранжирование не участвует.")
    if noise:
        notes.append(f"Отброшено как накрутка/услуга: {noise}.")
    if months is not None:
        notes.append(f"Оставлены лоты со сроком {months} мес.")
    return {"query": query, "notes": notes, "agent_note": AGENT_NOTE,
            "best": [asdict(o) for o in best]}


def _funpay_details(offer_id: int, reviews_limit: int) -> dict:
    reviews_limit = max(0, min(int(reviews_limit), 100))
    try:
        details = funpay.fetch_offer_details(int(offer_id), _http())
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc)}
    except OSError as exc:
        return {"error": f"Не удалось получить лот FunPay: {exc}"}
    result = {
        "platform": "funpay",
        "id": details.id,
        "url": details.url,
        "game": details.game,
        "title": details.title,
        "subscription_type": details.subscription_type,
        "price_rub": details.price_rub,
        "prices": details.prices,
        "auto_delivery": details.auto_delivery,
        "seller_id": details.seller_id,
        "guarantee": details.guarantee,
        "guarantee_title": details.guarantee_title,
        "guarantee_mismatch": details.guarantee_mismatch,
        "fields": details.fields,
        "description": details.description,
        "reviews_shown": len(details.reviews),
        "reviews": [asdict(r) for r in details.reviews[:reviews_limit]] if reviews_limit else [],
    }
    if details.guarantee_mismatch:
        result["warning"] = (
            f"⚠️ Гарантия в НАЗВАНИИ лота ({details.guarantee_title}) и в ОПИСАНИИ "
            f"({details.guarantee}) расходятся — уточните у продавца до покупки."
        )
    return result


def _plati_option_summary(product: "plati.PlatiProduct") -> list[dict]:
    """Плоский список вариантов вложенных опций с итоговой ценой в ₽."""
    out: list[dict] = []
    for group in product.option_groups:
        for v in group.variants:
            out.append({
                "option": group.label,
                "label": v.label,
                "price_rub": v.price_rub,
                "modify": v.modify,
                "is_default": v.is_default,
            })
    out.sort(key=lambda r: (r["price_rub"] is None, r["price_rub"] or 0))
    return out


def _plati_details(item_id: int, reviews_limit: int, reviews_page: int) -> dict:
    reviews_limit = max(0, min(int(reviews_limit), 100))
    reviews_page = max(1, min(int(reviews_page), 50))
    try:
        product = plati.fetch_product(int(item_id))
    except OSError as exc:
        return {"error": f"Не удалось получить товар plati: {exc}"}
    if product is None:
        return {"error": f"Товар {item_id} не найден на plati."}
    result = {"platform": "plati", **asdict(product)}
    result["price_variants"] = _plati_option_summary(product)
    if (product.price_min_rub is not None and product.price_rub is not None
            and product.price_min_rub > product.price_rub + 0.5):
        result["price_warning"] = (
            f"Реальная минимальная цена варианта ({product.price_min_rub:.2f} ₽) выше "
            f"базовой цены каталога ({product.price_rub:.2f} ₽): plati показывает 'от'. "
            "Смотрите price_variants/option_groups."
        )
    if reviews_limit and product.seller_id:
        try:
            page = plati.fetch_reviews(product.id, product.seller_id,
                                       rows=reviews_limit, page=reviews_page)
        except OSError as exc:
            result["reviews_error"] = str(exc)
        else:
            result["reviews"] = {
                "total": page.total,
                "good": page.total_good,
                "bad": page.total_bad,
                "total_pages": page.total_pages,
                "page": page.page,
                "returned": len(page.reviews),
                "items": [asdict(r) for r in page.reviews],
            }
    return result


@mcp.tool()
def funpay_lot_details(offer_id: int, reviews_limit: int = 25) -> dict:
    """Детали лота FunPay: поля карточки, описание и отзывы продавца (первая страница).

    offer_id — id из ссылки lots/offer?id=… . reviews_limit=0 отключает отзывы.
    """
    result = _funpay_details(offer_id, reviews_limit)
    result.setdefault("agent_note", AGENT_NOTE)
    return result


@mcp.tool()
def plati_lot_details(item_id: int, reviews_limit: int = 10, reviews_page: int = 1) -> dict:
    """Детали товара plati.market: описание, цена, продажи, продавец и отзывы.

    item_id — id из ссылки plati.market/itm/… . reviews_limit=0 отключает отзывы.
    """
    result = _plati_details(item_id, reviews_limit, reviews_page)
    result.setdefault("agent_note", AGENT_NOTE)
    return result


@mcp.tool()
def plati_lot_options(item_id: int) -> dict:
    """ВСЕ вложенные опции и варианты товара plati с ИТОГОВОЙ ценой в ₽.

    Каталог plati показывает «от» базовой цены, а реальная стоимость зависит от
    выбранного варианта (тип доступа, тариф, срок). Здесь у каждого варианта —
    итоговая цена price_rub и надбавка modify. Смотрите price_min_rub/price_max_rub.
    item_id — id из ссылки plati.market/itm/… .
    """
    try:
        product = plati.fetch_product(int(item_id))
    except OSError as exc:
        return {"error": f"Не удалось получить товар plati: {exc}"}
    if product is None:
        return {"error": f"Товар {item_id} не найден на plati."}
    return {
        "platform": "plati",
        "id": product.id,
        "title": product.name,
        "url": product.url,
        "base_price_rub": product.price_rub,
        "price_min_rub": product.price_min_rub,
        "price_max_rub": product.price_max_rub,
        "option_groups": [
            {
                "label": group.label,
                "type": group.type,
                "required": group.required,
                "variants": [
                    {
                        "label": v.label,
                        "price_rub": v.price_rub,
                        "modify": v.modify,
                        "is_default": v.is_default,
                    }
                    for v in group.variants
                ],
            }
            for group in product.option_groups
        ],
        "agent_note": AGENT_NOTE,
    }


@mcp.tool()
def get_lot_details(platform: str, lot_id: int, reviews_limit: int = 10) -> dict:
    """Детали лота на выбранной площадке: platform = "funpay" | "plati"."""
    p = (platform or "").strip().lower()
    if p == "funpay":
        result = _funpay_details(lot_id, reviews_limit)
    elif p == "plati":
        result = _plati_details(lot_id, reviews_limit, 1)
    else:
        return {"error": "platform должен быть 'funpay' или 'plati'."}
    result.setdefault("agent_note", AGENT_NOTE)
    return result


def _funpay_categories(query: str, limit: int) -> dict:
    if not (query or "").strip():
        return {"error": "Укажите запрос — название игры или раздела FunPay.", "categories": []}
    limit = max(1, min(int(limit), 100))
    try:
        cats = funpay.search_categories(query, _http())
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc), "categories": []}
    return {"platform": "funpay", "count": len(cats),
            "categories": [asdict(c) for c in cats[:limit]]}


def _funpay_category_lots(category_id: int, limit: int, contains: str | None,
                          months: float | None = None, sort: str = "price") -> dict:
    limit = max(1, min(int(limit), 200))
    try:
        offers = funpay.category_lots(int(category_id), _http())
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc), "offers": []}
    except OSError as exc:
        return {"error": f"Не удалось получить раздел FunPay: {exc}", "offers": []}
    total = len(offers)
    if contains:
        offers = [o for o in offers if funpay.matches_query(o.title, contains)]
    if months is not None:
        offers = [o for o in offers if title_has_months(o.title, months)]
    offers = sort_offers(offers, sort)
    return {"platform": "funpay", "category_id": int(category_id), "total": total,
            "matched": len(offers), "returned": min(limit, len(offers)),
            "agent_note": AGENT_NOTE,
            "offers": [asdict(o) for o in offers[:limit]]}


def _plati_categories(query: str, limit: int) -> dict:
    limit = max(1, min(int(limit), 200))
    try:
        cats = plati.search_categories(query or "", limit=limit)
    except OSError as exc:
        return {"error": f"Не удалось получить категории plati: {exc}", "categories": []}
    return {"platform": "plati", "count": len(cats),
            "categories": [asdict(c) for c in cats]}


def _plati_category_lots(game_id: int, id_c: int, page: int, rows: int) -> dict:
    rows = max(1, min(int(rows), 100))
    page = max(1, min(int(page), 50))
    try:
        total, offers = plati.fetch_category_lots(int(game_id), id_c=int(id_c), page=page, rows=rows)
    except OSError as exc:
        return {"error": f"Не удалось получить лоты категории plati: {exc}", "offers": []}
    offers.sort(key=lambda o: (o.price_rub is None, o.price_rub or 0))
    return {"platform": "plati", "category_id": int(game_id), "id_c": int(id_c),
            "page": page, "rows": rows, "total": total, "count": len(offers),
            "agent_note": AGENT_NOTE,
            "offers": [asdict(o) for o in offers]}


@mcp.tool()
def funpay_categories(query: str, limit: int = 50) -> dict:
    """Ищет разделы (игры) FunPay по названию.

    Возвращает id раздела, который затем передаётся в funpay_category_lots.
    """
    return _funpay_categories(query, limit)


@mcp.tool()
def funpay_category_lots(category_id: int, limit: int = 50, contains: str | None = None,
                         months: float | None = None, sort: str = "price") -> dict:
    """Лоты раздела FunPay по его id (из funpay_categories).

    contains — текстовый фильтр по названию лота; months — только лоты с указанным
    сроком (1/3/6/12/24 мес); sort — "price" (дешёвые первыми) или "price_desc".
    """
    return _funpay_category_lots(category_id, limit, contains, months, sort)


@mcp.tool()
def plati_categories(query: str = "", limit: int = 50) -> dict:
    """Категории (игры) plati.market по подстроке в названии или адресе.

    Возвращает id категории, который затем передаётся в plati_category_lots.
    """
    return _plati_categories(query, limit)


@mcp.tool()
def plati_category_lots(game_id: int, id_c: int = 0, page: int = 1, rows: int = 24) -> dict:
    """Лоты категории plati.market постранично, цена в ₽ (дешёвые первыми).

    game_id — id игры из plati_categories; id_c — подкатегория внутри игры (0 — все);
    page — номер страницы; rows — размер страницы.
    """
    return _plati_category_lots(game_id, id_c, page, rows)


@mcp.tool()
def get_categories(platform: str, query: str = "", limit: int = 50) -> dict:
    """Категории на выбранной площадке: platform = "funpay" | "plati"."""
    p = (platform or "").strip().lower()
    if p == "funpay":
        return _funpay_categories(query, limit)
    if p == "plati":
        return _plati_categories(query, limit)
    return {"error": "platform должен быть 'funpay' или 'plati'."}


@mcp.tool()
def get_category_lots(platform: str, category_id: int, limit: int = 50,
                      contains: str | None = None, id_c: int = 0, page: int = 1,
                      months: float | None = None, sort: str = "price") -> dict:
    """Лоты категории на выбранной площадке: platform = "funpay" | "plati".

    FunPay: limit/contains/months/sort. plati: id_c/page/limit (limit = размер страницы).
    """
    p = (platform or "").strip().lower()
    if p == "funpay":
        return _funpay_category_lots(category_id, limit, contains, months, sort)
    if p == "plati":
        return _plati_category_lots(category_id, id_c, page, limit)
    return {"error": "platform должен быть 'funpay' или 'plati'."}


def _funpay_chips_categories(query: str, limit: int) -> dict:
    limit = max(1, min(int(limit), 300))
    try:
        cats = funpay.search_chip_categories(query or "", _http(), limit=limit)
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc), "categories": []}
    except OSError as exc:
        return {"error": f"Не удалось получить категории валюты FunPay: {exc}", "categories": []}
    return {"platform": "funpay", "kind": "chips", "count": len(cats),
            "categories": [asdict(c) for c in cats]}


def _funpay_chips_lots(chip_id: int, server: str | None, limit: int) -> dict:
    limit = max(1, min(int(limit), 500))
    try:
        page, offers = funpay.chips_lots(int(chip_id), _http(), server=server, limit=limit)
    except funpay.FunPayRateLimited as exc:
        return {"error": str(exc), "offers": []}
    except OSError as exc:
        return {"error": f"Не удалось получить лоты валюты FunPay: {exc}", "offers": []}
    return {"platform": "funpay", "kind": "chips", "chip_id": int(chip_id),
            "title": page.title, "servers_total": len(page.servers),
            "total": len(page.offers), "returned": len(offers),
            "agent_note": AGENT_NOTE,
            "offers": [asdict(o) for o in offers]}


def _funpay_gold(server: str, chip_id: int, query: str, limit: int) -> dict:
    if not (server or "").strip():
        return {"error": "Укажите сервер (название или id).", "offers": []}
    limit = max(1, min(int(limit), 500))
    http = _http()
    tried: list[dict] = []
    if chip_id:
        candidates = [int(chip_id)]
    else:
        try:
            cats = funpay.search_chip_categories(query or "world of warcraft", http, limit=15)
        except funpay.FunPayRateLimited as exc:
            return {"error": str(exc), "offers": []}
        except OSError as exc:
            return {"error": f"Не удалось найти категорию валюты: {exc}", "offers": []}
        if not cats:
            return {"error": f"Категория валюты по запросу «{query}» не найдена.", "offers": []}
        candidates = [c.id for c in cats]
    for cid in candidates:
        try:
            page, offers = funpay.chips_lots(cid, http, server=server, limit=limit)
        except funpay.FunPayRateLimited as exc:
            return {"error": str(exc), "offers": []}
        except OSError as exc:
            return {"error": f"Не удалось получить лоты валюты FunPay: {exc}", "offers": []}
        tried.append({"chip_id": cid, "title": page.title, "matches": len(offers)})
        if offers:
            return {"platform": "funpay", "kind": "chips", "chip_id": cid,
                    "title": page.title, "servers_total": len(page.servers),
                    "total": len(page.offers), "returned": len(offers),
                    "agent_note": AGENT_NOTE,
                    "offers": [asdict(o) for o in offers], "tried": tried}
    return {"platform": "funpay", "kind": "chips", "chip_id": None, "title": None,
            "returned": 0, "offers": [],
            "error": f"Сервер «{server}» не найден ни в одной категории по запросу «{query}».",
            "tried": tried}


@mcp.tool()
def funpay_chips_categories(query: str = "", limit: int = 50) -> dict:
    """Категории валюты/золота FunPay (раздел «Валюта», страницы /chips/<id>/).

    query — подстрока в названии игры (например "world of warcraft"); пусто — все.
    Возвращает id категории для funpay_chips_lots. Это золото/монеты игровых серверов.
    """
    return _funpay_chips_categories(query, limit)


@mcp.tool()
def funpay_chips_lots(chip_id: int, server: str | None = None, limit: int = 100) -> dict:
    """Лоты валюты FunPay по id категории (из funpay_chips_categories), дешёвые первыми.

    server — необязательный фильтр по названию сервера (подстрока, без регистра) или id.
    Возвращает сервер, фракцию, продавца, количество (обычно в «к») и цену в ₽.
    """
    return _funpay_chips_lots(chip_id, server, limit)


@mcp.tool()
def funpay_gold(server: str, chip_id: int = 0, query: str = "world of warcraft",
                limit: int = 100) -> dict:
    """Золото/валюта конкретного сервера одним вызовом.

    server — название сервера или его id (обязательно). Если chip_id не задан,
    категория валюты подбирается по query (по умолчанию WoW). Дешёвые лоты первыми.
    """
    return _funpay_gold(server, chip_id, query, limit)


# --- Реестр площадок и внешние MCP ----------------------------------------

def _native_search(platform: str, query: str, limit: int) -> dict:
    """Поиск по встроенной площадке в единой форме."""
    if platform == "plati":
        offers = list(plati.iter_offers(query, max_pages=1))
        rows = [asdict(o) for o in offers]
        return {"platform": "plati", "count": len(rows), "offers": rows[:limit]}
    if platform == "funpay":
        try:
            offers = funpay.search_offers(query, _http(), cache_dir=CACHE_DIR,
                                          max_categories=2)
        except funpay.FunPayRateLimited as exc:
            return {"platform": "funpay", "error": str(exc), "offers": []}
        offers = sort_offers(offers, "price")
        return {"platform": "funpay", "count": len(offers),
                "offers": [asdict(o) for o in offers[:limit]]}
    return {"platform": platform, "error": f"platform «{platform}» не встроена.", "offers": []}


def _load_external(server_id: str) -> external.ExternalServer:
    server = external.find_server(server_id)
    if server is None:
        raise external.ExternalMCPError(
            f"Внешний MCP «{server_id}» не найден в config/external_servers.json.")
    if not server.enabled:
        raise external.ExternalMCPError(f"Внешний MCP «{server_id}» выключен (enabled=false).")
    return server


@mcp.tool()
def list_regions() -> dict:
    """Countries, categories, currencies and access modes for regional shopping."""
    return regions.list_regions(local=True)


@mcp.tool()
def search_region(country: str, category: str, query: str, limit: int = 3, offset: int = 0,
                  jp_category: str | None = None) -> dict:
    """Read-only search across up to three stores per page. Use next_offset. Ask before opening Desktop links."""
    return regions.search_region(country, category, query, limit, offset, jp_category, local=True)


@mcp.tool()
def list_platforms(include_external: bool = True, country: str | None = None, category: str | None = None) -> dict:
    """Список подключённых площадок: встроенные и внешние MCP.

    Для каждой площадки — краткое описание: доступ, авторизация, валюта, статус и
    источник. Полное описание одной площадки — в platform_info(platform).
    """
    if country is not None or category is not None:
        return regions.list_platforms(country, category, local=True, include_external=include_external)
    platforms = registry.all_platforms(include_external=include_external)
    return {"count": len(platforms), "platforms": platforms}


@mcp.tool()
def platform_info(platform: str) -> dict:
    """Полное описание площадки: доступ, авторизация, лимиты, возможности, источник.

    platform — id из list_platforms («plati», «funpay», «ozon», «avito», «ebay», …).
    """
    info = registry.platform_info(platform)
    if info is None:
        known = [p["id"] for p in registry.all_platforms()]
        return {"error": f"Площадка «{platform}» не найдена.", "known": known}
    return info


@mcp.tool()
def external_servers(check: bool = False) -> dict:
    """Внешние MCP из config/external_servers.json, подключённые внутрь нашего сервера.

    check=True — дополнительно подключиться к каждому включённому серверу и вернуть
    список его инструментов (требует доступной команды/эндпоинта, может занять время).
    """
    try:
        servers = external.load_servers()
    except external.ExternalMCPError as exc:
        return {"error": str(exc), "servers": []}
    rows = []
    for s in servers:
        row = {"id": s.id, "title": s.title or s.id, "platform": s.platform or s.id,
               "transport": s.transport, "enabled": s.enabled, "roles": s.roles,
               "access": s.access, "currency": s.currency, "notes": s.notes}
        if check and s.enabled:
            try:
                row["tools"] = [t["name"] for t in external.list_tools(s)]
            except external.ExternalMCPError as exc:
                row["error"] = str(exc)
        rows.append(row)
    return {"count": len(rows), "servers": rows}


@mcp.tool()
def external_tools(server_id: str) -> dict:
    """Список инструментов внешнего MCP (подключается и вызывает tools/list).

    server_id — id из external_servers, например «ozon».
    """
    try:
        server = _load_external(server_id)
        tools = external.list_tools(server)
    except external.ExternalMCPError as exc:
        return {"error": str(exc), "tools": []}
    return {"server": server.id, "platform": server.platform or server.id,
            "count": len(tools), "tools": tools}


def external_call(server_id: str, tool: str, arguments: str = "{}") -> dict:
    """Прозрачный вызов ЛЮБОГО инструмента внешнего MCP.

    server_id — id из external_servers; tool — имя из external_tools;
    arguments — JSON-объект с аргументами, напр. '{"query":"iphone","limit":10}'.
    """
    try:
        args = json.loads(arguments) if arguments and arguments.strip() else {}
    except ValueError as exc:
        return {"error": f"arguments — не JSON: {exc}"}
    if not isinstance(args, dict):
        return {"error": "arguments должен быть JSON-объектом."}
    try:
        server = _load_external(server_id)
        return external.call_tool(server, tool, args)
    except external.ExternalMCPError as exc:
        return {"error": str(exc)}


def register_external_server(id: str, title: str = "", platform: str = "",
                             transport: str = "stdio", command: str = "",
                             args: list[str] | None = None, env: dict | None = None,
                             url: str = "", headers: dict | None = None,
                             enabled: bool = True, roles: dict | None = None,
                             role_args: dict | None = None,
                             currency: str = "", region: str = "",
                             access: str = "external_mcp", notes: str = "",
                             replace: bool = False) -> dict:
    """Подключает внешний MCP площадки: добавляет запись в config/external_servers.json.

    Пример (stdio): register_external_server(id='ozon', command='npx',
    args=['-y','shopper-mcp'], platform='ozon', roles={'search':'search_products'}).
    Пример (http): transport='http', url='https://host/mcp', headers={...}.
    Секреты в конфиг не пишем — их задаёт сам вложенный сервер.
    """
    server_id = (id or "").strip()
    if not server_id:
        return {"error": "id обязателен."}
    transport = (transport or "stdio").strip().lower()
    if transport not in ("stdio", "http"):
        return {"error": "transport должен быть 'stdio' или 'http'."}
    if transport == "stdio" and not command:
        return {"error": "для transport='stdio' нужен command."}
    if transport == "http" and not url:
        return {"error": "для transport='http' нужен url."}
    server = external.ExternalServer(
        id=server_id, title=title or server_id, platform=platform or server_id,
        transport=transport, command=command, args=[str(a) for a in (args or [])],
        env={str(k): str(v) for k, v in (env or {}).items()},
        url=url, headers={str(k): str(v) for k, v in (headers or {}).items()},
        enabled=bool(enabled), roles={str(k): str(v) for k, v in (roles or {}).items()},
        role_args={
            str(role): dict(values) for role, values in (role_args or {}).items()
            if isinstance(values, dict)
        },
        region=region, currency=currency, access=access, notes=notes)
    try:
        result = external.register_server(server, replace=bool(replace))
    except OSError as exc:
        return {"error": f"Не удалось записать конфиг: {exc}"}
    result.setdefault("hint", "Инструменты площадки станут доступны через search_marketplace "
                              "с platform id площадки.")
    return result


@mcp.tool()
def search_marketplace(query: str, platforms: list[str] | None = None,
                       limit: int = 20, jp_category: str | None = None, country: str | None = None) -> dict:
    """Единый поиск по встроенным площадкам и внешним MCP.

    platforms — список id (по умолчанию встроенные: plati, funpay). Для поиска по
    внешнему MCP укажите его platform id (см. list_platforms).
    Wildberries: при проверке браузера остановитесь и попросите пользователя
    пройти её в отдельном профиле Chrome. После подтверждения повторите поиск
    в том же профиле (WB_TRANSPORT=dom). Не переносите cookies или токены в API.
    Цены WB Кошелька (raw.price_kind=wallet) указывайте отдельно от обычных.
    Для Японии: seven_eleven, familymart, lawson (например, query="鮭", jp_category="onigiri"),
    rakuten (ссылка для браузера). Категории см. в platform_info. Цены в JPY, остатки неизвестны.
    """
    international = platforms and all(pid.strip().lower() in (*japan.STORES, *world.SITES) for pid in platforms)
    if len(query.strip()) > 150 and platforms and any(pid.strip().lower() in world.SITES for pid in platforms):
        return {"error": "Maximum international query length: 150", "results": []}
    err = _check_query(query)
    if err and not (international and query.strip()):
        return {"error": err, "results": []}
    limit = max(1, min(int(limit), 100))
    if not platforms:
        platforms = ["plati", "funpay"]
    results = []
    for pid in platforms:
        p = (pid or "").strip().lower()
        if country is not None and (p not in regions.PLATFORMS or country.strip().upper() not in regions.markets_for(p)):
            results.append({"platform": p, "status": "unsupported_market"})
            continue
        if p in world.SITES:
            results.append(world.search(p, country.strip().upper() if country else None, query.strip(), limit, local=True))
            continue
        if p == "ebay" and country:
            from .ecosystem_provider import search
            results.append(search(p, query, limit, country=country.strip().upper()))
            continue
        if p in japan.STORES:
            results.append(japan.search(p, query.strip(), limit, jp_category))
            continue
        if p in registry.NATIVE_PLATFORMS:
            results.append(_native_search(p, query, limit))
            continue
        server = external.find_server(p)
        if server is None:
            results.append({"platform": p, "offers": [],
                            "error": "не найдена: нет встроенного адаптера и внешнего MCP "
                                     "с таким id"})
            continue
        if not server.enabled:
            results.append({"platform": p, "server": server.id, "offers": [],
                            "error": "внешний MCP выключен (enabled=false)"})
            continue
        results.append(external.search_external(server, query, limit))
    total = sum(len(r.get("offers", [])) for r in results)
    return {"query": query, "platforms": platforms, "total": total, "results": results}


def _coerce_id(value) -> int:
    if isinstance(value, bool):
        value = str(value)
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    import zlib
    return zlib.crc32(str(value).encode("utf-8")) & 0x7FFFFFFF


def _external_to_model(platform: str, offers: list[dict]) -> list:
    out = []
    for o in offers:
        if o.get("rankable") is False:
            continue
        out.append(compare.Offer(
            platform=platform,
            id=_coerce_id(o.get("id")),
            title=str(o.get("title") or ""),
            price_rub=o.get("price_rub"),
            seller=o.get("seller"),
            volume=o.get("volume") if isinstance(o.get("volume"), int) else None,
            funpay_rating=None,
            url=str(o.get("url") or "")))
    return out


@mcp.tool()
def compare_marketplace(query: str, platforms: list[str] | None = None, limit: int = 10,
                        exclude_noise: bool = True) -> dict:
    """Поиск и ранжирование по нескольким площадкам (встроенные + внешние MCP).

    Возвращает лучшие предложения по баллу (цена в ₽ и доверие продавца).
    """
    err = _check_query(query)
    if err:
        return {"error": err, "best": []}
    limit = max(1, min(int(limit), 50))
    if not platforms:
        platforms = ["plati", "funpay"]
    merged: list = []
    notes: list[str] = []
    for pid in platforms:
        p = (pid or "").strip().lower()
        if p in japan.STORES or p in world.SITES:
            notes.append(f"{p}: используйте search_marketplace, сравнение только в RUB")
        elif p == "plati":
            offers = list(plati.iter_offers(query, max_pages=1))
            merged += [compare.from_plati(o) for o in offers]
            notes.append(f"plati: {len(offers)}")
        elif p == "funpay":
            try:
                offers = funpay.search_offers(query, _http(), cache_dir=CACHE_DIR,
                                              max_categories=2)
            except funpay.FunPayRateLimited as exc:
                notes.append(f"funpay пропущен: {exc}")
            else:
                merged += [compare.from_funpay(o) for o in offers]
                notes.append(f"funpay: {len(offers)}")
        else:
            server = external.find_server(p)
            if server is None or not server.enabled:
                notes.append(f"{p} пропущен: внешний MCP не найден или выключен")
                continue
            res = external.search_external(server, query, limit=50)
            if res.get("error"):
                notes.append(f"{p} ошибка: {res['error']}")
                if res.get("diagnostic"):
                    notes.append(f"{p}: {res['diagnostic']}")
                continue
            rows = res.get("offers", [])
            ranked = _external_to_model(p, rows)
            merged += ranked
            if res.get("warning"):
                notes.append(f"{p}: {res['warning']}")
            notes.append(f"{p}: {len(rows)} results, {len(ranked)} ranking candidates (RUB only)")
    best = compare.rank(merged, limit=limit, exclude_noise=exclude_noise)
    return {"query": query, "platforms": platforms, "notes": notes,
            "best": [asdict(o) for o in best]}


if os.environ.get("MARKETPLACE_MCP_ADMIN_TOOLS") == "1":
    mcp.tool()(external_call)
    mcp.tool()(register_external_server)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
