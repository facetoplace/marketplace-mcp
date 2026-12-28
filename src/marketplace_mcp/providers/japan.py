"""Read one official Japanese category page, never infer store inventory."""

import re
import time
import unicodedata
from threading import Lock
from urllib.parse import quote, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup


STORES = {
    "seven_eleven": ("7-Eleven Japan", "https://www.sej.co.jp/products/a/{}/"),
    "familymart": ("FamilyMart Japan", "https://www.family.co.jp/goods/{}.html"),
    "lawson": ("Lawson Japan", "https://www.lawson.co.jp/recommend/original/{}/"),
    "rakuten": ("Rakuten Ichiba", "https://search.rakuten.co.jp/search/mall/?sitem={}"),
}

PAGES = {
    "seven_eleven": {"onigiri": "onigiri", "bento": "bento", "bread": "bread", "noodles": "men",
                     "dessert": "sweets", "ice": "ice_cream", "coffee": "sevencafe"},
    "familymart": {"onigiri": "omusubi", "bento": "obento", "bread": "bread", "noodles": "noodle",
                   "dessert": "dessert", "ice": "ice", "coffee": "cafe", "drinks": "drink"},
    "lawson": {"onigiri": "rice", "bento": "bento", "bread": "bakery", "noodles": "noodle",
               "dessert": "dessert", "ice": "select/icecreem", "coffee": "coffee", "drinks": "chilled/index.html"},
}
for pages in PAGES.values():
    pages.update({name: name for name in ("sushi", "sandwich", "pasta", "salad", "oden", "chukaman")})

KEYWORDS = {
    "onigiri": ("おにぎり", "おむすび", "онигири"), "bento": ("お弁当", "弁当", "бенто"),
    "sushi": ("寿司", "すし", "суши"), "sandwich": ("サンドイッチ", "サンド"),
    "bread": ("パン", "хлеб"), "noodles": ("麺", "そば", "うどん", "ラーメン"),
    "pasta": ("パスタ",), "salad": ("サラダ",), "dessert": ("デザート", "スイーツ"),
    "ice": ("アイスクリーム", "アイス"), "coffee": ("コーヒー", "кофе"),
    "oden": ("おでん",), "chukaman": ("中華まん",), "drinks": ("飲料", "ドリンク"),
}
SELECTORS = {
    "seven_eleven": (".list_inner .detail", ".item_ttl a", ".item_price", ".item_region, .item_launch"),
    "familymart": (".ly-mod-infoset3", ".ly-mod-infoset3-name", ".ly-mod-infoset3-price", ".ly-mod-infoset3-notes"),
    "lawson": (".productList a[href]", ".ttl", ".price", ".smalltxt, .date"),
}
_cache = {}
_locks = {store: Lock() for store in PAGES}


def _normalize(value):
    return "".join(unicodedata.normalize("NFKC", value).casefold().split())


def parse(platform, page_url, html):
    cards, title_selector, price_selector, notes_selector = SELECTORS[platform]
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for card in soup.select(cards):
        anchor = card if card.name == "a" else card.select_one("a[href]")
        title = card.select_one(title_selector)
        price = card.select_one(price_selector)
        if not anchor or not title or not price:
            continue
        url = urljoin(page_url, anchor["href"])
        if urlsplit(url).scheme != "https" or urlsplit(url).netloc != urlsplit(page_url).netloc:
            continue
        label = _normalize(price.get_text()).replace(",", "")
        tax = re.search(r"税込([0-9]+(?:\.[0-9]+)?)円|([0-9]+(?:\.[0-9]+)?)円\(税込\)", label)
        if not tax:
            continue
        rows.append({"platform": platform, "title": title.get_text(strip=True), "url": url,
                     "price": float(tax.group(1) or tax.group(2)), "currency": "JPY", "price_rub": None,
                     "tax_included": True, "rankable": False, "stock": None,
                     "notes": [note.get_text(strip=True)[:300] for note in card.select(notes_selector)][:5]})
    return rows


def _load(platform, url):
    with _locks[platform]:
        expires, rows = _cache.get(url, (0, []))
        if expires > time.monotonic():
            return rows
        response = httpx.get(url, timeout=10, headers={"User-Agent": "Marketplace-MCP/1.0"})
        response.raise_for_status()
        rows = parse(platform, url, response.content.decode("utf-8", errors="replace"))
        if rows:
            _cache[url] = (time.monotonic() + 900, rows)
        return rows


def search(platform, query, limit, category=None):
    market = {"platform": platform, "region": "JP", "currency": "JPY"}
    template = STORES[platform][1]
    if platform == "rakuten":
        return {**market, "status": "desktop_required", "requires_user_action": True, "limit": limit,
                "browser_session_start": {"runtime": "desktop", "profile_id": "marketplace-rakuten",
                                          "url": template.format(quote(query, safe=""))},
                "guidance": "Ask before opening Desktop. Read visible offers only. Never export tokens or buy."}
    text = _normalize(query)
    if not category:
        category = next((name for name, words in KEYWORDS.items() if text in (name, *words)), None)
    if category not in PAGES[platform]:
        return {**market, "status": "category_required", "categories": list(PAGES[platform]),
                "error": "Choose a supported category, then search by Japanese product name."}
    path = PAGES[platform][category]
    url = template.format(path).removesuffix("/") if path.endswith(".html") else template.format(path)
    scope = {**market, "category": category, "source": url, "coverage": "first_category_page_only"}
    try:
        rows = _load(platform, url)
    except httpx.HTTPError as exc:
        code = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
        return {**scope, "status": "unavailable", "status_code": code, "error": "Catalog unavailable"}
    if not rows:
        return {**scope, "status": "parser_drift", "error": "No recognizable priced product cards"}
    if text not in (category, *KEYWORDS[category]):
        rows = [row for row in rows if text in _normalize(row["title"])]
    return {**scope, "status": "ok", "offers": rows[:limit], "count": len(rows[:limit])}
