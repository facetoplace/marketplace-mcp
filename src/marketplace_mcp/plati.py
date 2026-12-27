"""Поиск по plati.market через публичный search.ashx (без ключа).

Ограничения, проверенные на живых данных:
- номер страницы передаётся как ``pagenum`` (в документации ``page_num`` не работает);
- ``pagesize`` до 100;
- запрос короче 3 символов возвращает пустой результат;
- дубли между страницами встречаются, поэтому результаты дедуплицируются по ``id``.
"""

from __future__ import annotations

import html as _html
import json
import re
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Iterator

from selectolax.lexbor import LexborHTMLParser

SEARCH_URL = "https://plati.io/api/search.ashx"
ITEM_URL = "https://plati.market/itm/{id}"
PRODUCT_URL = "https://api.digiseller.com/api/products/{id}/data"
REVIEWS_URL = "https://api.digiseller.com/api/reviews"
USER_AGENT = "Mozilla/5.0 (marketplace-mcp)"
MIN_QUERY_LEN = 3
PAGE_SIZE = 100
GAMES_SITEMAP_URL = "https://plati.market/games.xml"
CATEGORY_BLOCK_URL = "https://plati.market/asp/block_goods_category_2.asp"


@dataclass(frozen=True)
class PlatiOffer:
    id: int
    name: str
    price_rub: float | None
    seller_name: str | None
    seller_id: int | None
    seller_rating: float | None
    numsold: int | None
    url: str


def _to_float(value: Any) -> float | None:
    try:
        return float(value) if value not in (None, "", 0, "0") else None
    except (TypeError, ValueError):
        return None


def _to_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_item(raw: dict[str, Any]) -> PlatiOffer | None:
    """Превращает одну запись ответа в PlatiOffer. Без id или названия запись пропускается."""
    item_id = _to_int(raw.get("id"))
    name = raw.get("name")
    if item_id is None or not name:
        return None
    return PlatiOffer(
        id=item_id,
        name=str(name),
        price_rub=_to_float(raw.get("price_rur")),
        seller_name=raw.get("seller_name") or None,
        seller_id=_to_int(raw.get("seller_id")),
        seller_rating=_to_float(raw.get("seller_rating")),
        numsold=_to_int(raw.get("numsold")),
        url=ITEM_URL.format(id=item_id),
    )


def _fetch_page(query: str, page: int, opener: Callable[[str], bytes]) -> dict[str, Any]:
    params = urllib.parse.urlencode(
        {"query": query, "pagesize": PAGE_SIZE, "pagenum": page, "response": "json"}
    )
    raw = opener(f"{SEARCH_URL}?{params}")
    return json.loads(raw.decode("utf-8"))


def _default_opener(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def iter_offers(
    query: str,
    max_pages: int = 5,
    opener: Callable[[str], bytes] | None = None,
    pause_sec: float = 0.5,
) -> Iterator[PlatiOffer]:
    """Постранично отдаёт уникальные предложения по запросу.

    ``opener`` подменяется в тестах, чтобы не ходить в сеть.
    """
    query = query.strip()
    if len(query) < MIN_QUERY_LEN:
        return
    fetch = opener or _default_opener
    seen: set[int] = set()
    total_pages: int | None = None
    for page in range(1, max_pages + 1):
        if total_pages is not None and page > total_pages:
            break
        data = _fetch_page(query, page, fetch)
        if total_pages is None:
            total_pages = int(data.get("Totalpages") or 0)
        items = data.get("items") or []
        if not items:
            break
        for raw in items:
            offer = parse_item(raw)
            if offer is None or offer.id in seen:
                continue
            seen.add(offer.id)
            yield offer
        if page < max_pages and (total_pages is None or page < total_pages):
            time.sleep(pause_sec)


@dataclass(frozen=True)
class PlatiPeriod:
    """Вариант срока подписки из опций товара plati.

    ``price_rub`` — итоговая цена в ₽ (базовая цена + надбавка варианта).
    ``modify`` — исходная надбавка из API («+400 RUB», «+17,60 USD»).
    """
    label: str
    months: float | None
    price_rub: float | None
    modify: str | None


@dataclass(frozen=True)
class PlatiOptionVariant:
    """Один вариант вложенной опции товара plati (напр. «ChatGPT PRO 100 (5X)»).

    ``price_rub`` — итоговая цена этого варианта в ₽ (база + надбавка варианта),
    а не «от» из каталога. ``modify`` — исходная надбавка из API («+18 USD»).
    """
    label: str
    value: int | None
    price_rub: float | None
    modify: str | None
    modify_value: float | None
    modify_type: str | None
    is_default: bool


@dataclass(frozen=True)
class PlatiOption:
    """Группа вложенных опций товара plati (напр. «Выберите тип доступа»)."""
    label: str
    type: str
    required: bool
    option_id: int | None
    variants: tuple[PlatiOptionVariant, ...]


@dataclass(frozen=True)
class PlatiProduct:
    id: int
    name: str
    price: float | None
    currency: str | None
    seller_id: int | None
    seller_name: str | None
    sales: int | None
    good_reviews: int | None
    bad_reviews: int | None
    description: str | None
    url: str
    images: list[str]
    price_rub: float | None = None       # базовая цена в ₽ (prices.default.RUB, иначе initial)
    periods: tuple[PlatiPeriod, ...] = ()  # варианты срока (1/3/6/12 мес и т. п.)
    option_groups: tuple[PlatiOption, ...] = ()  # ВСЕ вложенные опции с ценами вариантов
    price_min_rub: float | None = None   # минимальная реальная цена среди вариантов
    price_max_rub: float | None = None   # максимальная реальная цена среди вариантов


@dataclass(frozen=True)
class PlatiPeriodOffer:
    """Предложение поиска, у которого найден вариант нужного срока.

    ``period_price_rub`` — цена именно этого срока (₽), ``months`` — какой срок
    выбран (может отличаться от запрошенного, если точного нет).
    """
    offer: PlatiOffer
    months: float | None
    period_price_rub: float | None
    period_label: str | None


@dataclass(frozen=True)
class PlatiReview:
    id: int | None
    type: str | None  # good | bad
    date: str | None
    text: str | None
    answer: str | None  # комментарий продавца


@dataclass(frozen=True)
class PlatiReviewPage:
    total: int
    total_good: int
    total_bad: int
    total_pages: int
    page: int
    reviews: list[PlatiReview]


def _html_to_text(html: str | None) -> str | None:
    if not html:
        return None
    text = LexborHTMLParser(html).text(separator="\n", strip=True)
    return text or None


_MONTH_RE = re.compile(r"^\s*(\d+(?:[.,]\d+)?)[^\d]{0,18}?(?:мес|month)", re.IGNORECASE)


def _prices_base_and_rate(product: dict[str, Any]) -> tuple[float | None, float | None]:
    """Базовая цена в ₽ и курс площадки (₽ за 1 единицу валюты товара).

    Каталог plati показывает цену ``prices.initial`` (часто со скидкой), но
    надбавки вложенных опций считаются от регулярной цены ``prices.default``.
    Поэтому базой берём ``default.RUB`` (при отсутствии — ``initial.RUB``), а
    курс — как отношение ``default.RUB / default.USD`` (иначе ``initial``).
    """
    prices = product.get("prices") or {}
    default = prices.get("default") or {}
    initial = prices.get("initial") or {}
    default_rub = _to_float(default.get("RUB"))
    initial_rub = _to_float(initial.get("RUB"))
    default_usd = _to_float(default.get("USD"))
    initial_usd = _to_float(initial.get("USD"))
    base_rub = default_rub or initial_rub
    if default_rub and default_usd:
        rate = default_rub / default_usd
    elif initial_rub and initial_usd:
        rate = initial_rub / initial_usd
    else:
        rate = None
    return base_rub, rate


def _variant_modify_value(var: dict[str, Any]) -> float | None:
    mv = var.get("modify_value")
    if mv in (None, ""):
        return 0.0
    try:
        return float(mv)
    except (TypeError, ValueError):
        return None


def _variant_total_rub(var: dict[str, Any], base_rub: float | None,
                       rate: float | None) -> float | None:
    """Итоговая цена варианта в ₽ = базовая цена + надбавка варианта."""
    mv = _variant_modify_value(var)
    if mv is None:
        return None
    mt = (var.get("modify_type") or "").upper()
    if mt not in ("RUB", "USD", "EUR", "%") or mv == 0:
        return base_rub
    if mt == "RUB":
        return (base_rub + mv) if base_rub is not None else None
    if mt == "%":
        return (base_rub * (1 + mv / 100.0)) if base_rub is not None else None
    if rate is not None and base_rub is not None:
        return base_rub + mv * rate
    return base_rub


def parse_options(product: dict[str, Any], base_rub: float | None = None,
                  rate: float | None = None) -> tuple[PlatiOption, ...]:
    """Разбирает ВСЕ вложенные опции товара и цену каждого варианта в ₽.

    Каталог plati показывает «от» базовой цены, а реальная стоимость зависит от
    выбранного варианта: здесь для каждого варианта считается итоговая цена.
    """
    if base_rub is None or rate is None:
        b, r = _prices_base_and_rate(product)
        if base_rub is None:
            base_rub = b
        if rate is None:
            rate = r
    groups: list[PlatiOption] = []
    for opt in product.get("options") or []:
        variants: list[PlatiOptionVariant] = []
        for var in opt.get("variants") or []:
            variants.append(PlatiOptionVariant(
                label=_html.unescape((var.get("text") or "").strip()),
                value=_to_int(var.get("value")),
                price_rub=_variant_total_rub(var, base_rub, rate),
                modify=var.get("modify") or None,
                modify_value=_variant_modify_value(var),
                modify_type=(var.get("modify_type") or None) or None,
                is_default=bool(_to_int(var.get("default")) or 0),
            ))
        groups.append(PlatiOption(
            label=_html.unescape((opt.get("label") or "").strip()),
            type=(opt.get("type") or ""),
            required=bool(_to_int(opt.get("required")) or 0),
            option_id=_to_int(opt.get("id")),
            variants=tuple(variants),
        ))
    return tuple(groups)


def parse_periods(product: dict[str, Any]) -> tuple[float | None, tuple[PlatiPeriod, ...]]:
    """Извлекает базовую цену в ₽ и варианты срока подписки из опций товара.

    Возвращает (base_rub, periods); у каждого варианта срока — итоговая цена в ₽
    (база + надбавка), а не «от» из каталога.
    """
    base_rub, rate = _prices_base_and_rate(product)
    periods: list[PlatiPeriod] = []
    for opt in product.get("options") or []:
        if opt.get("type") != "radio":
            continue
        for var in opt.get("variants") or []:
            label = _html.unescape((var.get("text") or "").strip())
            m = _MONTH_RE.match(label)
            if not m:
                continue
            months = _to_float(m.group(1).replace(",", "."))
            periods.append(PlatiPeriod(
                label=label,
                months=months,
                price_rub=_variant_total_rub(var, base_rub, rate),
                modify=var.get("modify") or None,
            ))
    return base_rub, tuple(periods)


def find_period(periods: tuple[PlatiPeriod, ...] | list[PlatiPeriod], months: float | int | None) -> PlatiPeriod | None:
    """Возвращает вариант срока, ближайший к ``months`` (точное совпадение в приоритете)."""
    if not periods or months is None:
        return None
    target = float(months)
    exact = [p for p in periods if p.months == target]
    if exact:
        return exact[0]
    known = [p for p in periods if p.months is not None]
    if not known:
        return None
    return min(known, key=lambda p: abs(p.months - target))


def search_period_offers(
    query: str,
    months: float | int,
    max_pages: int = 1,
    enrich: int = 20,
    opener: Callable[[str], bytes] | None = None,
    pause_sec: float = 0.5,
    nearest: bool = False,
) -> list[PlatiPeriodOffer]:
    """Ищет товары и оставляет те, у которых есть вариант срока ``months``.

    Поиск plati отдаёт только базовую цену, поэтому для каждого найденного товара
    (не более ``enrich``) подтягиваются опции через ``api/products/<id>/data`` и
    берётся цена нужного срока. Возвращает список по возрастанию цены этого срока;
    товары без такой цены пропускаются. При ``nearest=True`` берётся ближайший срок,
    если точного нет. ``opener`` подменяется в тестах.
    """
    fetch = opener or _default_opener
    target = float(months)
    results: list[PlatiPeriodOffer] = []
    for index, offer in enumerate(iter_offers(query, max_pages=max_pages, opener=fetch, pause_sec=pause_sec)):
        if enrich and index >= enrich:
            break
        try:
            product = fetch_product(offer.id, opener=fetch)
        except (OSError, ValueError):
            product = None
        period = None
        if product:
            if nearest:
                period = find_period(product.periods, target)
            else:
                period = next((p for p in product.periods if p.months == target), None)
        if period is None or period.price_rub is None:
            continue
        results.append(
            PlatiPeriodOffer(
                offer=offer,
                months=period.months,
                period_price_rub=period.price_rub,
                period_label=period.label,
            )
        )
    results.sort(key=lambda r: (r.period_price_rub is None, r.period_price_rub or 0))
    return results


def parse_product(data: dict[str, Any]) -> PlatiProduct | None:
    """Разбирает ответ ``api/products/<id>/data``. Без id или названия — None."""
    product = data.get("product") or {}
    item_id = _to_int(product.get("id"))
    name = product.get("name")
    if item_id is None or not name:
        return None
    stats = product.get("statistics") or {}
    seller = product.get("seller") or {}
    images = [img.get("url") for img in (product.get("preview_imgs") or []) if img.get("url")]
    base_rub, rate = _prices_base_and_rate(product)
    periods = parse_periods(product)[1]
    option_groups = parse_options(product, base_rub, rate)
    variant_prices = [v.price_rub for g in option_groups for v in g.variants
                      if v.price_rub is not None]
    return PlatiProduct(
        id=item_id,
        name=str(name),
        price=_to_float(product.get("price")),
        currency=product.get("currency") or None,
        seller_id=_to_int(seller.get("id")),
        seller_name=seller.get("name") or None,
        sales=_to_int(stats.get("sales")),
        good_reviews=_to_int(stats.get("good_reviews")),
        bad_reviews=_to_int(stats.get("bad_reviews")),
        description=_html_to_text(product.get("info")),
        url=product.get("card_url") or ITEM_URL.format(id=item_id),
        images=images,
        price_rub=base_rub,
        periods=periods,
        option_groups=option_groups,
        price_min_rub=min(variant_prices) if variant_prices else base_rub,
        price_max_rub=max(variant_prices) if variant_prices else base_rub,
    )


def fetch_product(item_id: int, opener: Callable[[str], bytes] | None = None) -> PlatiProduct | None:
    """Полные данные товара (описание, продажи, продавец). Ключ не нужен."""
    fetch = opener or _default_opener
    url = f"{PRODUCT_URL.format(id=item_id)}?format=json&transp=cors"
    return parse_product(json.loads(fetch(url).decode("utf-8")))


def parse_reviews(data: dict[str, Any], page: int = 1) -> PlatiReviewPage:
    reviews: list[PlatiReview] = []
    for raw in data.get("review") or []:
        reviews.append(
            PlatiReview(
                id=_to_int(raw.get("id")),
                type=raw.get("type") or None,
                date=raw.get("date") or None,
                text=(raw.get("info") or "").strip() or None,
                answer=(raw.get("comment") or "").strip() or None,
            )
        )
    return PlatiReviewPage(
        total=_to_int(data.get("totalItems")) or 0,
        total_good=_to_int(data.get("totalGood")) or 0,
        total_bad=_to_int(data.get("totalBad")) or 0,
        total_pages=_to_int(data.get("totalPages")) or 0,
        page=page,
        reviews=reviews,
    )


def fetch_reviews(
    item_id: int,
    seller_id: int,
    rows: int = 20,
    page: int = 1,
    opener: Callable[[str], bytes] | None = None,
) -> PlatiReviewPage:
    """Отзывы о товаре. Нужны ``product_id`` и ``seller_id``, ключ не нужен."""
    fetch = opener or _default_opener
    params = urllib.parse.urlencode(
        {
            "seller_id": seller_id,
            "product_id": item_id,
            "rows": rows,
            "page": page,
            "format": "json",
            "transp": "cors",
        }
    )
    return parse_reviews(json.loads(fetch(f"{REVIEWS_URL}?{params}").decode("utf-8")), page=page)


# --- Категории (игры) и лоты раздела ---
# Категории plati берутся из публичного sitemap игр games.xml: /games/<slug>/<id>/,
# где id игры и есть категория. Лоты категории отдаёт внутренний эндпоинт каталога
# block_goods_category_2.asp (id_cb = id игры, id_c = подкатегория, page/rows —
# постранично). Ключ не нужен.

_GAME_LOC = re.compile(r"<loc>https://plati\.market/games/([^/<]+)/(\d+)/</loc>")
_ITEM_HREF = re.compile(r"/itm/[^/]+/(\d+)")


@dataclass(frozen=True)
class PlatiCategory:
    id: int
    slug: str
    name: str
    url: str


def _title_from_slug(slug: str) -> str:
    return slug.replace("-", " ").replace("_", " ").strip().title()


def _parse_price(text: str | None) -> float | None:
    if not text:
        return None
    cleaned = text.replace("\xa0", " ").replace("\u2009", " ")
    match = re.search(r"\d[\d\s.,]*", cleaned)
    if not match:
        return None
    number = match.group(0).replace(" ", "").replace(",", ".")
    if number.count(".") > 1:  # «1.234.56» → «1234.56»
        head, _, tail = number.rpartition(".")
        number = head.replace(".", "") + "." + tail
    try:
        value = float(number)
    except ValueError:
        return None
    return value or None


def parse_games_xml(xml_text: str) -> list[PlatiCategory]:
    """Разбирает sitemap игр plati.market в список категорий (по id игры, без дублей)."""
    seen: dict[int, PlatiCategory] = {}
    for slug, raw_id in _GAME_LOC.findall(xml_text):
        game_id = int(raw_id)
        if game_id in seen:
            continue
        seen[game_id] = PlatiCategory(
            id=game_id,
            slug=slug,
            name=_title_from_slug(slug),
            url=f"https://plati.market/games/{slug}/{game_id}/",
        )
    return list(seen.values())


def search_categories(
    query: str,
    limit: int = 50,
    opener: Callable[[str], bytes] | None = None,
) -> list[PlatiCategory]:
    """Категории (игры) plati, в названии или адресе которых есть подстрока запроса."""
    fetch = opener or _default_opener
    categories = parse_games_xml(fetch(GAMES_SITEMAP_URL).decode("utf-8", "replace"))
    needle = query.strip().lower()
    if not needle:
        return categories[:limit] if limit and limit > 0 else categories
    matched = [c for c in categories if needle in c.name.lower() or needle in c.slug.lower()]
    return matched[:limit] if limit and limit > 0 else matched


def parse_category_items(html: str) -> list[PlatiOffer]:
    """Разбирает HTML-фрагмент каталога plati (карточки ``li.section-list__item``)."""
    tree = LexborHTMLParser(html)
    offers: list[PlatiOffer] = []
    seen: set[int] = set()
    for card in tree.css("li.section-list__item"):
        link = card.css_first("a[href*='/itm/']")
        if link is None:
            continue
        href = link.attributes.get("href") or ""
        match = _ITEM_HREF.search(href)
        item_id = _to_int(link.attributes.get("product_id")) or (int(match.group(1)) if match else None)
        if item_id is None or item_id in seen:
            continue
        seen.add(item_id)
        title = (link.attributes.get("title") or link.text(strip=True) or "").strip()
        seller_node = card.css_first("span.caption-semibold")
        price_node = card.css_first("span.title-bold")
        offers.append(
            PlatiOffer(
                id=item_id,
                name=title,
                price_rub=_parse_price(price_node.text(strip=True) if price_node else None),
                seller_name=seller_node.text(strip=True) if seller_node else None,
                seller_id=None,
                seller_rating=None,
                numsold=None,
                url=f"https://plati.market{href}" if href.startswith("/") else (href or ITEM_URL.format(id=item_id)),
            )
        )
    return offers


def fetch_category_lots(
    game_id: int,
    id_c: int = 0,
    page: int = 1,
    rows: int = 24,
    opener: Callable[[str], bytes] | None = None,
) -> tuple[int | None, list[PlatiOffer]]:
    """Лоты категории plati постранично.

    ``game_id`` — id игры из games.xml (id_cb). ``id_c`` — подкатегория внутри игры
    (0 — все), ``rows`` — размер страницы. Возвращает общее число лотов (только на
    странице 1) и список лотов этой страницы.
    """
    fetch = opener or _default_opener
    params = urllib.parse.urlencode(
        {
            "id_cb": int(game_id),
            "id_c": int(id_c),
            "sort": 0,
            "page": int(page),
            "rows": int(rows),
            "curr": "RUB",
            "lang": "ru",
        }
    )
    raw = fetch(f"{CATEGORY_BLOCK_URL}?{params}").decode("utf-8", "replace")
    header = re.match(r"\s*(\d+)\|", raw)
    total = int(header.group(1)) if header else None
    return total, parse_category_items(raw)
