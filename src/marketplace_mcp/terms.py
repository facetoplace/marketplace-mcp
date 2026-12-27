"""Сопоставление срока подписки в названиях лотов.

Названия лотов на FunPay и plati пишутся свободным текстом: «12 месяцев»,
«1 год», «12 MONTHS», «полгода». Функции здесь переводят номер срока в набор
регулярных выражений и проверяют, упоминается ли этот срок в заголовке.

Числовые шаблоны начинаются с ``(?<!\\d)`` — иначе «1 мес» ложно совпало бы с
«11 месяцев». Для 12 месяцев дополнительно принимаются «год»/«year»/«annual».
"""

from __future__ import annotations

import re

# Хвост слова «месяц»/«months»: сам «мес» без окончания и «месяц…»/«months».
# Раньше здесь был голый «мес», из-за чего ложно совпадали «место/места/мессенджер».
_MONTH_SUFFIX = r"мес(?:яц\w*)?\b"
_MONTH_SUFFIX_EN = r"months?\b"
# «год» в любом падеже (год/года/году/годов/годовая), но не внутри слова
# («полгода» — это 6 месяцев, не 12).
_YEAR_WORD = r"(?<![а-яёa-z0-9])год\w*"

# Срок → регулярные выражения (нижний регистр). Ключи — целые месяцы.
TERM_PATTERNS: dict[int, tuple[str, ...]] = {
    1: (rf"(?<!\d)1\s*{_MONTH_SUFFIX}", rf"(?<!\d)1\s*{_MONTH_SUFFIX_EN}"),
    3: (rf"(?<!\d)3\s*{_MONTH_SUFFIX}", rf"(?<!\d)3\s*{_MONTH_SUFFIX_EN}"),
    6: (rf"(?<!\d)6\s*{_MONTH_SUFFIX}", rf"(?<!\d)6\s*{_MONTH_SUFFIX_EN}", r"пол\s*года",
        r"half[\s-]*year"),
    12: (
        rf"(?<!\d)12\s*{_MONTH_SUFFIX}",
        rf"(?<!\d)12\s*{_MONTH_SUFFIX_EN}",
        rf"(?<!\d)1\s*{_YEAR_WORD}",
        _YEAR_WORD,
        r"(?<!\d)1\s*years?\b",
        r"years?\b",
        r"annual",
    ),
    24: (rf"(?<!\d)24\s*{_MONTH_SUFFIX}", rf"(?<!\d)24\s*{_MONTH_SUFFIX_EN}",
         rf"(?<!\d)2\s*{_YEAR_WORD}", r"(?<!\d)2\s*years?\b"),
}

_REGEX_CACHE: dict[int, re.Pattern[str]] = {}


def months_key(months: float | int | None) -> int | None:
    """Приводит срок к целому числу месяцев, если он целый. Иначе None."""
    if months is None:
        return None
    try:
        value = float(months)
    except (TypeError, ValueError):
        return None
    if value != int(value):
        return None
    return int(value)


def months_regex(months: float | int) -> re.Pattern[str]:
    """Регулярное выражение, совпадающее с упоминанием срока ``months`` в тексте."""
    key = months_key(months) or int(months)
    cached = _REGEX_CACHE.get(key)
    if cached is not None:
        return cached
    patterns = TERM_PATTERNS.get(key) or (
        rf"(?<!\d){key}\s*(?:{_MONTH_SUFFIX}|{_MONTH_SUFFIX_EN})",
    )
    regex = re.compile("|".join(patterns), re.IGNORECASE)
    _REGEX_CACHE[key] = regex
    return regex


def title_has_months(title: str | None, months: float | int | None) -> bool:
    """True, если в заголовке упомянут срок ``months``."""
    if not title or months is None:
        return False
    return bool(months_regex(months).search(title.lower()))


def sort_offers(offers: list, sort: str = "price") -> list:
    """Сортирует список предложений по цене в ₽.

    sort: "price" — дешёвые первыми (по умолчанию), "price_desc" — дорогие первыми.
    Предложения без цены всегда в конце.
    """
    reverse = sort == "price_desc"
    return sorted(offers, key=lambda o: (o.price_rub is None, (o.price_rub or 0) * (-1 if reverse else 1)))
