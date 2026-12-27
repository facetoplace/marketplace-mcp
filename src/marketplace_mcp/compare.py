"""Объединение предложений двух площадок и отбор лучших.

Итоговый балл (0..1, выше лучше):
    score = PRICE_WEIGHT * price_score + TRUST_WEIGHT * trust_score

- price_score: по рангу цены в ₽ среди всех предложений с ценой (доля дороже = балл; дешевле = выше).
- trust_score: «объём» продавца (отзывы FunPay или продажи plati), процентиль внутри своей
  площадки. Для FunPay дополнительно умножается на рейтинг/5 (шкала известна).
  Рейтинг plati не используется: его шкала неизвестна (сырые значения вида 36299).

Предложения без цены в ₽ в ранжирование не попадают, но остаются в выдаче с score=None.
Веса и правила здесь, их можно поменять в одном месте.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass, field, replace

from .funpay import FunPayOffer
from .plati import PlatiOffer
from .terms import title_has_months

PRICE_WEIGHT = 0.7
TRUST_WEIGHT = 0.3

# Слова-«шумы»: подстроки в названии, которые означают не товар подписки, а накрутку
# или услугу, часто попадающую в поиск по бренду (например «spotify прослушивания»).
NOISE_PATTERNS: tuple[str, ...] = (
    "накрутк",
    "раскрутк",
    "прослушиван",
    "прослуш",
    "подписчик",
    "слушател",
    "плейлист",
    "playlist",
    "followers",
    "listeners",
    "reposts",
    "лайк",
    "likes",
    "просмотр",
    "views",
    # ещё «мусор» из поиска: советы/статьи, услуги «популярности», «сохранения».
    "совет",
    "популярност",
    "сохранен",
)

# Латинские токены ищем по границе слова (\b), иначе «views» ловит «reviews»,
# а «likes» — «...slides». Кириллические основы оставляем как подстроки.
_NOISE_RE = re.compile(
    "|".join(
        rf"\b{re.escape(p)}" if p.isascii() and p.isalnum() else re.escape(p)
        for p in NOISE_PATTERNS
    )
)


def is_noise(title: str | None) -> bool:
    """True, если заголовок похож на накрутку/услугу, а не на товар подписки."""
    return bool(_NOISE_RE.search((title or "").lower()))


@dataclass(frozen=True)
class Offer:
    platform: str  # "funpay" | "plati"
    id: int
    title: str
    price_rub: float | None
    seller: str | None
    volume: int | None  # отзывы FunPay или продажи plati
    funpay_rating: int | None  # только FunPay, шкала 0–5
    url: str
    score: float | None = field(default=None, compare=False)


def from_funpay(o: FunPayOffer) -> Offer:
    return Offer(
        platform="funpay",
        id=o.id,
        title=o.title,
        price_rub=o.price_rub,
        seller=o.seller_name,
        volume=o.seller_reviews,
        funpay_rating=o.seller_rating,
        url=o.url,
    )


def from_plati(o: PlatiOffer) -> Offer:
    return Offer(
        platform="plati",
        id=o.id,
        title=o.name,
        price_rub=o.price_rub,
        seller=o.seller_name,
        volume=o.numsold,
        funpay_rating=None,
        url=o.url,
    )


def _dedupe(offers: list[Offer]) -> list[Offer]:
    seen: set[tuple[str, int]] = set()
    out: list[Offer] = []
    for o in offers:
        key = (o.platform, o.id)
        if key in seen:
            continue
        seen.add(key)
        out.append(o)
    return out


def _percentiles(values: dict[int, int | None]) -> dict[int, float]:
    """Для каждого индекса возвращает долю предложений с объёмом не больше данного (0..1)."""
    known = sorted(v for v in values.values() if v is not None)
    if not known:
        return {}
    n = len(known)
    out: dict[int, float] = {}
    for idx, v in values.items():
        if v is None:
            continue
        below_or_equal = sum(1 for x in known if x <= v)
        out[idx] = below_or_equal / n
    return out


def rank(
    offers: list[Offer],
    limit: int = 10,
    exclude_noise: bool = False,
    months: float | int | None = None,
) -> list[Offer]:
    """Возвращает до ``limit`` лучших предложений с баллом, по убыванию балла.

    exclude_noise — отбросить накрутки/услуги (см. ``is_noise``).
    months — оставить только предложения с указанным сроком в названии.
    """
    offers = _dedupe(offers)
    if exclude_noise:
        offers = [o for o in offers if not is_noise(o.title)]
    if months is not None:
        offers = [o for o in offers if title_has_months(o.title, months)]
    priced = [(i, o) for i, o in enumerate(offers) if o.price_rub is not None and o.price_rub > 0]
    if not priced:
        return []

    # Балл цены по рангу: доля предложений, которые дороже данного. Линейная нормировка
    # min..max сжимала всё в диапазон около 1.0 из-за дорогих выбросов.
    sorted_prices = sorted(o.price_rub for _, o in priced)
    n = len(sorted_prices)

    trust_by_platform: dict[str, dict[int, float]] = {}
    for platform in {o.platform for _, o in priced}:
        volumes = {i: o.volume for i, o in priced if o.platform == platform}
        trust_by_platform[platform] = _percentiles(volumes)

    scored: list[Offer] = []
    for i, o in priced:
        if n == 1:
            price_score = 1.0
        else:
            pricier = n - bisect.bisect_right(sorted_prices, o.price_rub)
            price_score = pricier / (n - 1)
        trust = trust_by_platform[o.platform].get(i, 0.0)
        if o.platform == "funpay" and o.funpay_rating is not None:
            trust *= max(0.0, min(o.funpay_rating, 5)) / 5.0
        score = PRICE_WEIGHT * price_score + TRUST_WEIGHT * trust
        scored.append(replace(o, score=round(score, 4)))

    scored.sort(key=lambda o: (-(o.score or 0), o.price_rub or 0, o.platform, o.id))
    return scored[:limit]


def merge(funpay: list[FunPayOffer], plati: list[PlatiOffer]) -> list[Offer]:
    return [from_funpay(o) for o in funpay] + [from_plati(o) for o in plati]
