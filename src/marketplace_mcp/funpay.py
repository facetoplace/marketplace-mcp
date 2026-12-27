"""Поиск предложений на FunPay без авторизации.

Цепочка: запрос → поиск игр и разделов через ``games/promoFilter`` →
разделы ``/lots/<id>/`` → лоты через funpayparsers → фильтр по словам запроса.

Ограничения, проверенные на живых данных (13.12.2026):
- поиска по лотам на сайте нет, есть только поиск по играм и их разделам;
- цены в ₽ только на русской версии сайта (``/lots/<id>/``), ``/en/`` отдаёт EUR;
- раздел отдаёт до ~4000 уникальных лотов в HTML, полноту по счётчику сайта не сверяли;
- на частые запросы сайт отвечает 429: между запросами пауза не меньше 1,5 с.
"""

from __future__ import annotations

import base64
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

from selectolax.lexbor import LexborHTMLParser

BASE = "https://funpay.com"
PROMO_URL = f"{BASE}/games/promoFilter"
CATEGORY_URL = f"{BASE}/lots/{{id}}/"
USER_AGENT = "Mozilla/5.0 (marketplace-mcp)"
MIN_INTERVAL_SEC = 1.5
CACHE_TTL_SEC = 30 * 60
_CATEGORY_ID_RE = re.compile(r"/lots/(\d+)/?")


class FunPayRateLimited(RuntimeError):
    """Сайт ответил 429 даже после повтора."""


class Http(Protocol):
    def get(self, url: str) -> str: ...
    def post_form(self, url: str, data: dict[str, str]) -> str: ...


@dataclass(frozen=True)
class FunPayCategory:
    game: str
    name: str
    id: int

    @property
    def url(self) -> str:
        return CATEGORY_URL.format(id=self.id)


@dataclass(frozen=True)
class FunPayOffer:
    id: int
    title: str
    price_rub: float | None
    seller_name: str | None
    seller_rating: int | None  # шкала FunPay 0–5
    seller_reviews: int | None
    stock: int | None  # поле amount из карточки лота
    category: str
    url: str


class UrllibHttp:
    """Минимальный клиент с паузой между запросами и одним повтором при 429."""

    def __init__(self, min_interval: float = MIN_INTERVAL_SEC, timeout: float = 30.0):
        self._min_interval = min_interval
        self._timeout = timeout
        self._last = 0.0

    def _wait(self) -> None:
        delta = time.monotonic() - self._last
        if delta < self._min_interval:
            time.sleep(self._min_interval - delta)

    def _send(self, req: urllib.request.Request) -> str:
        for attempt in (1, 2):
            self._wait()
            self._last = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                    return resp.read().decode("utf-8", errors="replace")
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt == 1:
                    time.sleep(10)
                    continue
                if exc.code == 429:
                    raise FunPayRateLimited("FunPay ответил 429 дважды подряд") from exc
                raise
        raise AssertionError("недостижимо")

    def get(self, url: str) -> str:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        return self._send(req)

    def post_form(self, url: str, data: dict[str, str]) -> str:
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "User-Agent": USER_AGENT,
                "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            },
        )
        raw = self._send(req)
        # promoFilter отдаёт JSON вида {"html": "..."}
        return json.loads(raw).get("html", "")


def parse_categories(promo_html: str) -> list[FunPayCategory]:
    """Достаёт разделы из HTML ответа promoFilter. Дубли по id убираются."""
    tree = LexborHTMLParser(promo_html)
    seen: set[int] = set()
    out: list[FunPayCategory] = []
    for block in tree.css("div.promo-game-item"):
        title_node = block.css_first("div.game-title a")
        game = title_node.text(strip=True) if title_node else ""
        for link in block.css("ul li a"):
            href = link.attributes.get("href") or ""
            m = _CATEGORY_ID_RE.search(href)
            if not m:
                continue
            cat_id = int(m.group(1))
            if cat_id in seen:
                continue
            seen.add(cat_id)
            out.append(FunPayCategory(game=game, name=link.text(strip=True), id=cat_id))
    return out


def search_categories(query: str, http: Http) -> list[FunPayCategory]:
    query = query.strip()
    if len(query) < 2:
        return []
    html = http.post_form(PROMO_URL, {"query": query})
    return parse_categories(html)


def _price_rub(money) -> float | None:
    # в RU-версии валюта ₽; если валюта другая, цену в ₽ не знаем
    if money is None or getattr(money, "character", None) != "₽":
        return None
    try:
        return float(money.value)
    except (TypeError, ValueError):
        return None


def parse_offers(category_html: str, category_name: str) -> list[FunPayOffer]:
    """Разбирает лоты раздела через funpayparsers. Лоты без id пропускаются."""
    from funpayparsers.parsers.offer_previews_parser import OfferPreviewsParser

    raw_offers = OfferPreviewsParser(category_html).parse()
    seen: set[int] = set()
    out: list[FunPayOffer] = []
    for o in raw_offers:
        try:
            offer_id = int(o.id)
        except (TypeError, ValueError):
            continue
        if offer_id in seen:
            continue
        seen.add(offer_id)
        seller = o.seller
        out.append(
            FunPayOffer(
                id=offer_id,
                title=(o.title or "").strip(),
                price_rub=_price_rub(o.price),
                seller_name=getattr(seller, "username", None),
                seller_rating=getattr(seller, "rating", None),
                seller_reviews=getattr(seller, "reviews_amount", None),
                stock=o.amount,
                category=category_name,
                url=f"{BASE}/lots/offer?id={offer_id}",
            )
        )
    return out


def fetch_category(category: FunPayCategory, http: Http) -> list[FunPayOffer]:
    html = http.get(category.url)
    return parse_offers(html, category.name)


def category_lots(category_id: int, http: Http, name: str | None = None) -> list[FunPayOffer]:
    """Лоты раздела FunPay по его id (название раздела не обязательно)."""
    category = FunPayCategory(game="", name=name or f"Раздел {category_id}", id=int(category_id))
    return fetch_category(category, http)


def matches_query(title: str, query: str) -> bool:
    """Все слова запроса (от 2 символов) должны встречаться в названии, без учёта регистра."""
    words = [w for w in re.split(r"\s+", query.lower().strip()) if len(w) >= 2]
    low = title.lower()
    return bool(words) and all(w in low for w in words)


def _cache_path(cache_dir: Path, category_id: int) -> Path:
    return cache_dir / f"funpay_category_{category_id}.json"


def load_cached(cache_dir: Path, category_id: int, now: float | None = None) -> list[FunPayOffer] | None:
    path = _cache_path(cache_dir, category_id)
    if not path.exists():
        return None
    now = time.time() if now is None else now
    data = json.loads(path.read_text(encoding="utf-8"))
    if now - data.get("saved_at", 0) > CACHE_TTL_SEC:
        return None
    return [FunPayOffer(**row) for row in data["offers"]]


def save_cached(cache_dir: Path, category_id: int, offers: list[FunPayOffer], now: float | None = None) -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    payload = {"saved_at": time.time() if now is None else now,
               "offers": [asdict(o) for o in offers]}
    _cache_path(cache_dir, category_id).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def search_offers(
    query: str,
    http: Http,
    cache_dir: Path | None = None,
    max_categories: int = 3,
    contains: str | None = None,
) -> list[FunPayOffer]:
    """Главная функция: запрос → разделы → все лоты разделов.

    Запрос совпадает с названием игры/раздела, поэтому лоты берутся целиком.
    Текстовый фильтр по названиям лотов необязателен (``contains``): названия лотов
    часто на русском («робуксов» вместо «roblox»), и строгий фильтр по запросу отсекал всё.
    Берёт не больше ``max_categories`` разделов, чтобы не нагружать сайт.
    """
    results: list[FunPayOffer] = []
    for category in search_categories(query, http)[:max_categories]:
        offers = load_cached(cache_dir, category.id) if cache_dir else None
        if offers is None:
            offers = fetch_category(category, http)
            if cache_dir:
                save_cached(cache_dir, category.id, offers)
        results.extend(o for o in offers if not contains or matches_query(o.title, contains))
    return results


OFFER_URL = f"{BASE}/lots/offer?id={{id}}"


@dataclass(frozen=True)
class FunPayReview:
    date: str | None
    rating: int | None  # 1..5, если показан
    text: str | None
    item: str | None  # что покупали (подпись к отзыву)
    answer: str | None  # ответ продавца
    user: str | None = None  # покупатель, если раскрыт


@dataclass(frozen=True)
class FunPayLotDetails:
    id: int
    url: str
    game: str | None
    fields: dict[str, str]
    description: str | None
    price_rub: float | None
    prices: dict[str, float]
    auto_delivery: bool
    seller_id: int | None
    reviews: list[FunPayReview]
    # Имя лота = «Краткое описание» в карточке (не путать с game).
    title: str | None = None
    subscription_type: str | None = None
    guarantee: str | None = None            # что обещано в описании
    guarantee_title: str | None = None      # что обещано в имени лота
    guarantee_mismatch: bool = False        # имя и описание расходятся


_GUARANTEE_DURATION_RE = re.compile(
    r"(\d+)\s*(час\w*|ч\b|день|дн\w*|сут\w*|недел\w*|мес\w*|год\w*|г\b|лет)",
    re.IGNORECASE,
)
_GUARANTEE_ENDLESS_RE = re.compile(r"навсегда|бессрочн\w*|пожизненн\w*|вечн\w*", re.IGNORECASE)

_TIME_UNIT_DAYS = (
    ("сек", 1 / 86400), ("мин", 1 / 1440), ("час", 1 / 24), ("ч", 1 / 24),
    ("день", 1), ("дн", 1), ("сут", 1), ("недел", 7), ("мес", 30),
    ("год", 365), ("г", 365), ("лет", 365),
)


def _guarantee_days(raw: str | None) -> float | None:
    """Переводит «6 ч», «30 дней», «1 месяц», «навсегда» в дни (для сравнения)."""
    if not raw:
        return None
    if _GUARANTEE_ENDLESS_RE.search(raw):
        return 10 ** 9
    match = _GUARANTEE_DURATION_RE.search(raw)
    if not match:
        return None
    unit = match.group(2).lower()
    for prefix, factor in _TIME_UNIT_DAYS:
        if unit.startswith(prefix):
            return int(match.group(1)) * factor
    return None


def extract_guarantee(text: str | None) -> str | None:
    """Достаёт фразу о гарантии со сроком из текста («ГАРАНТИЯ 6Ч», «Гарантия — 1 час»).

    Срок ищется ПОСЛЕ слова «гарантия» (только вперёд, чтобы не путать со сроком
    подписки перед словом); из найденных берётся ближайший.
    """
    if not text:
        return None
    best: tuple[int, str] | None = None
    for match in re.finditer(r"гарант\w*", text, re.IGNORECASE):
        hi = min(len(text), match.end() + 140)
        window = text[match.end():hi]
        for duration in _GUARANTEE_DURATION_RE.finditer(window):
            if best is None or duration.start() < best[0]:
                best = (duration.start(), f"{duration.group(1)} {duration.group(2).lower()}".strip())
        if best is None and _GUARANTEE_ENDLESS_RE.search(window):
            best = (0, "бессрочная")
    return best[1] if best else None


def _decode_price_guard(raw: str | None) -> dict[str, float]:
    """Разбирает поле ``price_guard`` страницы лота.

    Значение — base64 от строки вида ``rub:1.15|usd:0.01326|eur:0.0123``.
    """
    if not raw:
        return {}
    try:
        text = base64.b64decode(raw).decode("ascii", errors="replace")
    except (ValueError, TypeError):
        return {}
    out: dict[str, float] = {}
    for part in text.split("|"):
        key, _, value = part.partition(":")
        try:
            out[key.strip()] = float(value)
        except ValueError:
            continue
    return out


def _input_value(tree: LexborHTMLParser, name: str) -> str | None:
    node = tree.css_first(f'input[name="{name}"]')
    return node.attributes.get("value") if node else None


def parse_offer_details(html: str, offer_id: int) -> FunPayLotDetails:
    """Разбирает страницу лота ``/lots/offer?id=N`` без авторизации.

    Отзывы на странице — отзывы продавца; обычно показана только первая страница.
    """
    tree = LexborHTMLParser(html)
    fields: dict[str, str] = {}
    for item in tree.css("div.param-list div.param-item"):
        name = item.css_first("h5")
        values = item.css("div")
        if name and values:
            key = name.text(strip=True)
            if key:
                fields[key] = values[-1].text(strip=True)

    reviews: list[FunPayReview] = []
    for node in tree.css("div.review-list div.review-item"):
        date = node.css_first(".review-item-date")
        text = node.css_first(".review-item-text")
        detail = node.css_first(".review-item-detail")
        answer = node.css_first(".review-item-answer")
        user = node.css_first(".review-item-user a")
        rating = None
        for el in node.css(".review-item-rating div"):
            match = re.fullmatch(r"rating([1-5])", el.attributes.get("class") or "")
            if match:
                rating = int(match.group(1))
                break
        reviews.append(
            FunPayReview(
                date=date.text(strip=True) if date else None,
                rating=rating,
                text=text.text(strip=True) if text else None,
                item=detail.text(strip=True) if detail else None,
                answer=answer.text(strip=True) if answer else None,
                user=user.text(strip=True) if user and user.text(strip=True) else None,
            )
        )

    prices = _decode_price_guard(_input_value(tree, "price_guard"))
    seller_raw = _input_value(tree, "user_id")
    seller_id = int(seller_raw) if seller_raw and seller_raw.isdigit() else None
    title = fields.get("Краткое описание")
    description = fields.get("Подробное описание") or title
    guarantee_title = extract_guarantee(title)
    guarantee = extract_guarantee(description)
    g_title_days = _guarantee_days(guarantee_title)
    g_desc_days = _guarantee_days(guarantee)
    guarantee_mismatch = bool(
        g_title_days is not None and g_desc_days is not None and g_title_days != g_desc_days
    )
    return FunPayLotDetails(
        id=offer_id,
        url=OFFER_URL.format(id=offer_id),
        game=fields.get("Название игры"),
        fields=fields,
        description=description,
        price_rub=prices.get("rub"),
        prices=prices,
        auto_delivery=bool(tree.css_first("i.auto-dlv-icon")),
        seller_id=seller_id,
        reviews=reviews,
        title=title,
        subscription_type=fields.get("Тип подписки"),
        guarantee=guarantee,
        guarantee_title=guarantee_title,
        guarantee_mismatch=guarantee_mismatch,
    )


def fetch_offer_details(offer_id: int, http: Http) -> FunPayLotDetails:
    """Скачивает и разбирает страницу лота.

    Внимание: funpay.com/robots.txt запрещает ``/*/offer`` (страницы отдельных лотов).
    Функция используется только для одиночных запросов по конкретному лоту.
    """
    html = http.get(OFFER_URL.format(id=offer_id))
    return parse_offer_details(html, offer_id)


# --- Валюта / золото: раздел /chips/ -------------------------------------------------

CHIPS_URL = f"{BASE}/chips/{{id}}/"
_CHIPS_LINK_RE = re.compile(r"/chips/(\d+)/")
_CHIPS_ID_RE = re.compile(r"[?&]id=([^&]+)")


@dataclass(frozen=True)
class FunPayChipCategory:
    """Категория валюты/золота FunPay (страница ``/chips/<id>/``)."""

    id: int
    name: str

    @property
    def url(self) -> str:
        return CHIPS_URL.format(id=self.id)


@dataclass(frozen=True)
class FunPayChipOffer:
    """Один лот валюты/золота из раздела ``/chips/<id>/``."""

    id: str
    url: str
    server: str | None
    server_id: int | None
    side: str | None  # фракция/сторона, если указана
    seller_name: str | None
    seller_id: int | None
    seller_reviews: int | None
    amount: float | None  # количество, как на сайте (обычно в «к» — тысячах)
    price_rub: float | None  # цена в ₽ за единицу, как показано на сайте


@dataclass(frozen=True)
class FunPayChipsPage:
    chip_id: int
    title: str | None
    servers: dict[int, str]  # id сервера -> название (из фильтра select)
    offers: list[FunPayChipOffer]


def _num_or_none(text: str | None, integer: bool = False):
    if not text:
        return None
    cleaned = text.replace("\xa0", "").replace(" ", "").replace("\u2009", "")
    match = re.search(r"\d+(?:[.,]\d+)?", cleaned)
    if not match:
        return None
    value = match.group().replace(",", ".")
    try:
        return int(float(value)) if integer else float(value)
    except ValueError:
        return None


def parse_chip_categories(home_html: str) -> list[FunPayChipCategory]:
    """Список категорий валюты (``/chips/<id>/``) из HTML главной страницы FunPay.

    Дубли по id убираются; название-заглушка «Валюта» из навигации не затирает
    настоящее название игры, если оно уже найдено.
    """
    tree = LexborHTMLParser(home_html)
    names: dict[int, str] = {}
    for anchor in tree.css('a[href*="/chips/"]'):
        href = anchor.attributes.get("href") or ""
        match = _CHIPS_LINK_RE.search(href)
        if not match:
            continue
        name = anchor.text(strip=True)
        if not name:
            continue
        cid = int(match.group(1))
        if cid not in names or names[cid] == "Валюта":
            names[cid] = name
    return [FunPayChipCategory(id=cid, name=name) for cid, name in sorted(names.items())]


def parse_chips_page(html: str, chip_id: int) -> FunPayChipsPage:
    """Разбирает страницу валюты ``/chips/<id>/``: заголовок, серверы и лоты."""
    tree = LexborHTMLParser(html)
    h1 = tree.css_first("h1")
    title = h1.text(strip=True) if h1 else None

    servers: dict[int, str] = {}
    for option in tree.css("select option"):
        value = option.attributes.get("value") or ""
        if value.isdigit():
            servers[int(value)] = option.text(strip=True)

    offers: list[FunPayChipOffer] = []
    for anchor in tree.css("a.tc-item"):
        href = anchor.attributes.get("href") or ""
        url = href if href.startswith("http") else f"{BASE}{href}"
        id_match = _CHIPS_ID_RE.search(url)
        raw_server = anchor.attributes.get("data-server")
        server_id = int(raw_server) if raw_server and raw_server.isdigit() else None

        server_node = anchor.css_first("div.tc-server")
        side_node = anchor.css_first("div.tc-side")
        seller_node = anchor.css_first("div.media-user-name")
        reviews_node = anchor.css_first("div.media-user-reviews")
        avatar = anchor.css_first("div.avatar-photo")
        seller_id = None
        if avatar:
            user_match = re.search(r"/users/(\d+)/", avatar.attributes.get("data-href") or "")
            if user_match:
                seller_id = int(user_match.group(1))

        amount_node = anchor.css_first("div.tc-amount")
        amount = None
        if amount_node:
            amount = _num_or_none(amount_node.attributes.get("data-s") or amount_node.text(strip=True))

        price_node = anchor.css_first("div.tc-price")
        price = _num_or_none(price_node.text(strip=True)) if price_node else None

        offers.append(
            FunPayChipOffer(
                id=id_match.group(1) if id_match else "",
                url=url,
                server=server_node.text(strip=True) if server_node else None,
                server_id=server_id,
                side=side_node.text(strip=True) if side_node else None,
                seller_name=seller_node.text(strip=True) if seller_node else None,
                seller_id=seller_id,
                seller_reviews=_num_or_none(reviews_node.text(strip=True), integer=True) if reviews_node else None,
                amount=amount,
                price_rub=price,
            )
        )
    return FunPayChipsPage(chip_id=chip_id, title=title, servers=servers, offers=offers)


def chip_categories(http: Http) -> list[FunPayChipCategory]:
    """Скачивает главную страницу и возвращает список категорий валюты."""
    return parse_chip_categories(http.get(f"{BASE}/"))


def search_chip_categories(query: str, http: Http, limit: int = 50) -> list[FunPayChipCategory]:
    """Категории валюты по подстроке в названии игры (без учёта регистра)."""
    needle = (query or "").strip().lower()
    cats = chip_categories(http)
    if needle:
        cats = [c for c in cats if needle in c.name.lower()]
    return cats[: max(1, limit)]


def fetch_chips(chip_id: int, http: Http) -> FunPayChipsPage:
    """Скачивает и разбирает страницу валюты ``/chips/<id>/``."""
    return parse_chips_page(http.get(CHIPS_URL.format(id=int(chip_id))), int(chip_id))


def chips_lots(
    chip_id: int,
    http: Http,
    server: str | None = None,
    limit: int | None = None,
) -> tuple[FunPayChipsPage, list[FunPayChipOffer]]:
    """Лоты категории валюты, дешёвые первыми.

    ``server`` — необязательный фильтр: подстрока в названии сервера (без учёта регистра)
    или его числовой id. Возвращает страницу целиком и отфильтрованный список лотов.
    """
    page = fetch_chips(chip_id, http)
    offers = page.offers
    if server:
        needle = server.strip().lower()
        offers = [
            o for o in offers
            if (o.server and needle in o.server.lower()) or str(o.server_id) == needle
        ]
    offers = sorted(offers, key=lambda o: (o.price_rub is None, o.price_rub or 0))
    if limit:
        offers = offers[: max(1, limit)]
    return page, offers
