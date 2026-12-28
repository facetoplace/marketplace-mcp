"""Fixed international storefronts and opt-in read-only MCP providers."""

import json
import os
import re
from pathlib import Path
from urllib.parse import quote, urlsplit


SITES = {}


def _site(platform, title, country, currency, categories, url):
    SITES.setdefault(platform, {})[country] = {
        "title": title, "currency": currency, "categories": categories.split(), "url": url,
    }


AMAZON = {
    "US": ("com", "USD"), "GB": ("co.uk", "GBP"), "DE": ("de", "EUR"), "CA": ("ca", "CAD"),
    "AU": ("com.au", "AUD"), "FR": ("fr", "EUR"), "IT": ("it", "EUR"), "ES": ("es", "EUR"),
    "JP": ("co.jp", "JPY"), "MX": ("com.mx", "MXN"), "BR": ("com.br", "BRL"), "IN": ("in", "INR"),
    "NL": ("nl", "EUR"), "PL": ("pl", "PLN"), "SE": ("se", "SEK"), "TR": ("com.tr", "TRY"),
    "AE": ("ae", "AED"), "SA": ("sa", "SAR"), "SG": ("sg", "SGD"), "EG": ("eg", "EGP"),
    "BE": ("com.be", "EUR"), "ZA": ("co.za", "ZAR"), "IE": ("ie", "EUR"),
}
for country, (suffix, currency) in AMAZON.items():
    _site("amazon", "Amazon", country, currency, "retail electronics books home", f"https://www.amazon.{suffix}/s?k=")

for country, (suffix, path) in {
    "DE": ("de", "preisvergleich"), "AT": ("at", "preisvergleich"), "GB": ("co.uk", "compare"),
    "FR": ("fr", "prechcat"), "IT": ("it", "confronta-prezzi"), "ES": ("es", "precios"),
}.items():
    _site("idealo", "idealo", country, "GBP" if country == "GB" else "EUR", "comparison electronics retail",
          f"https://www.idealo.{suffix}/{path}/MainSearchProductCategory.html?q=")

for country, (host, currency) in {
    "AR": ("mercadolibre.com.ar", "ARS"), "BR": ("mercadolivre.com.br", "BRL"),
    "MX": ("mercadolibre.com.mx", "MXN"), "CL": ("mercadolibre.cl", "CLP"),
    "CO": ("mercadolibre.com.co", "COP"), "PE": ("mercadolibre.com.pe", "PEN"),
    "UY": ("mercadolibre.com.uy", "UYU"), "EC": ("mercadolibre.com.ec", "USD"),
}.items():
    _site("mercadolibre", "Mercado Livre" if country == "BR" else "Mercado Libre", country, currency,
          "retail electronics", f"https://www.{host}/")

_site("walmart", "Walmart", "US", "USD", "retail groceries electronics", "https://www.walmart.com/search?q=")
_site("flipkart", "Flipkart", "IN", "INR", "retail electronics", "https://www.flipkart.com/search?q=")
_site("jd", "JD.com", "CN", "CNY", "retail electronics", "https://search.jd.com/Search?keyword=")
_site("1688", "1688", "CN", "CNY", "wholesale", "https://s.1688.com/selloffer/offer_search.htm?keywords=")
_site("xiaohongshu", "Xiaohongshu", "CN", "CNY", "discovery", "https://www.xiaohongshu.com/search_result?keyword=")
_site("aliexpress_ca", "AliExpress Canada", "CA", "CAD", "retail", "https://www.aliexpress.com/wholesale?SearchText=")
_site("digikala", "Digikala", "IR", "TOMAN", "retail electronics", "https://www.digikala.com/search/?q=")
_site("wallapop", "Wallapop", "ES", "EUR", "resale classifieds", "https://es.wallapop.com/app/search?keywords=")
_site("vinted", "Vinted", "ES", "EUR", "resale fashion", "https://www.vinted.es/catalog?search_text=")
_site("etsy", "Etsy", "US", "USD", "retail handmade", "https://www.etsy.com/search?q=")
_site("facebook_marketplace", "Facebook Marketplace", "US", "USD", "resale classifieds",
      "https://www.facebook.com/marketplace/search/?query=")
_site("depop", "Depop", "US", "USD", "resale fashion", "https://www.depop.com/search/?q=")
_site("poshmark", "Poshmark", "US", "USD", "resale fashion", "https://poshmark.com/search?query=")
_site("keepa", "Keepa", "US", "USD", "price_history", "https://keepa.com/")

for country, (suffix, currency) in {
    "SG": ("sg", "SGD"), "ID": ("co.id", "IDR"), "TH": ("co.th", "THB"), "MY": ("com.my", "MYR"),
    "VN": ("vn", "VND"), "PH": ("ph", "PHP"), "TW": ("tw", "TWD"), "BR": ("com.br", "BRL"),
}.items():
    _site("shopee", "Shopee", country, currency, "retail electronics fashion", f"https://shopee.{suffix}/search?keyword=")
    if country not in ("TW", "BR"):
        domain = "com.ph" if country == "PH" else suffix
        _site("lazada", "Lazada", country, currency, "retail electronics fashion", f"https://www.lazada.{domain}/catalog/?q=")
for country, (suffix, currency) in {"NG": ("com.ng", "NGN"), "KE": ("co.ke", "KES"), "EG": ("com.eg", "EGP")}.items():
    _site("jumia", "Jumia", country, currency, "retail electronics", f"https://www.jumia.{suffix}/catalog/?q=")
for country, currency in (("AE", "AED"), ("SA", "SAR"), ("EG", "EGP")):
    _site("noon", "Noon", country, currency, "retail electronics", f"https://www.noon.com/{country.lower()}-en/search/?q=")
_site("coupang", "Coupang", "KR", "KRW", "retail groceries", "https://www.coupang.com/np/search?q=")
_site("trendyol", "Trendyol", "TR", "TRY", "retail fashion", "https://www.trendyol.com/sr?q=")
_site("kaspi", "Kaspi", "KZ", "KZT", "retail electronics", "https://kaspi.kz/shop/search/?text=")

LOGIMU = {"US", "GB", "DE", "CA", "AU", "FR", "IT", "ES", "JP", "MX", "BR"}
HOSTED = {
    "idealo": ("https://mcp.idealo.com/mcp", "search_products"),
    "logimu": ("https://api.logimu.com/mcp", "search"),
    "digikala": ("https://digikala-mcp.mmdju.workers.dev/mcp", "search_digikala"),
}


def hosted(platform, country):
    if country == "IN" and platform in ("amazon", "flipkart"):
        return "india"
    if platform == "walmart" or (platform == "amazon" and country in LOGIMU):
        return "logimu"
    return platform if platform in HOSTED else None


def india_command():
    path = "Scripts/shopping-mcp.exe" if os.name == "nt" else "bin/shopping-mcp"
    return Path(__file__).resolve().parents[3] / ".local" / "india" / path


def enabled(provider):
    if not provider:
        return False
    if provider == "india":
        return os.getenv("MARKETPLACE_INDIA_ENABLED") == "1" and india_command().is_file()
    if provider == "digikala":
        return os.getenv("MARKETPLACE_DIGIKALA_ENABLED") == "1"
    return bool(os.getenv(f"MARKETPLACE_{provider.upper()}_TOKEN"))


def _hosted_search(provider, platform, country, query, limit):
    from .. import external

    if provider == "india":
        binding = external.ExternalServer(id="india", command=str(india_command()))
        return external.call_tool(binding, LOCAL[platform, country][1], {"query": query}, timeout=15)
    url, tool = HOSTED[provider]
    token = os.getenv(f"MARKETPLACE_{provider.upper()}_TOKEN") if provider != "digikala" else None
    binding = external.ExternalServer(id=provider, transport="http", url=url,
                                      headers={"Authorization": f"Bearer {token}"} if token else {})
    if provider == "idealo":
        arguments = {"country": country, "query": query}
    elif provider == "logimu":
        market = "uk" if country == "GB" else country.lower()
        arguments = {"marketplace": "walmart" if platform == "walmart" else f"amazon-{market}", "q": query, "limit": limit}
    else:
        arguments = {"query": query, "limit": limit}
    return external.call_tool(binding, tool, arguments, timeout=12)


LOCAL = {
    ("amazon", "IN"): ("india", "amazon_search"), ("flipkart", "IN"): ("india", "search_products"),
    ("jd", "CN"): ("jd_taobao", "search_products"), ("aliexpress_ca", "CA"): ("ali_ca", "search_products"),
    ("etsy", "US"): ("etsy", "search_listings"), ("depop", "US"): ("secondhand", "search_marketplace"),
    ("poshmark", "US"): ("secondhand", "search_marketplace"),
    ("facebook_marketplace", "US"): ("secondhand", "search_marketplace"),
    ("wallapop", "ES"): ("mercadillo", "buscar_anuncios"), ("vinted", "ES"): ("mercadillo", "buscar_anuncios"),
    ("keepa", "US"): ("keepa", "keepa_price_history"),
}


def local_binding(platform, country):
    from .. import external

    spec = LOCAL.get((platform, country))
    if not spec:
        return None
    binding = external.find_server("local_" + spec[0])
    if binding and binding.enabled and not binding.module and binding.transport == "stdio":
        return binding
    return None


def _local_args(platform, query, limit):
    if platform == "jd":
        return {"platform": "jd", "keyword": query, "include_details": False, "max_results": limit}
    if platform == "etsy":
        return {"keywords": query, "limit": limit}
    if platform in ("wallapop", "vinted"):
        return {"producto": query, "mercados": [platform], "limite_por_mercado": limit}
    if platform == "facebook_marketplace":
        location, _, term = query.partition(":")
        if not location.strip() or not term.strip():
            raise ValueError("Use City, ST:query")
        return {"marketplace": "facebook", "location": location.strip(), "query": term.strip(), "limit": limit}
    if platform in ("depop", "poshmark"):
        return {"marketplace": platform, "query": query, "limit": limit}
    if platform == "keepa":
        if not re.fullmatch(r"[A-Z0-9]{10}", query):
            raise ValueError("Supply a US ASIN")
        return {"asin": query, "domain": 1, "dataType": 0, "days": 30}
    return {"query": query}


def _offers(result, currency, limit):
    data = result.get("data")
    if isinstance(data, dict) and set(data) == {"result"}:
        data = data["result"]
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except ValueError:
                return {"status": "parser_drift"}
    if result.get("is_error") or not isinstance(data, dict) or data.get("error") or data.get("errors"):
        return {"status": "unavailable"}
    rows = next((data[key] for key in ("items", "products", "results", "listings", "anuncios")
                 if isinstance(data.get(key), list)), None)
    if rows is None:
        return {"status": "parser_drift"}
    offers = []
    for row in rows[:limit]:
        if not isinstance(row, dict):
            return {"status": "parser_drift"}
        title = row.get("title") or row.get("name") or row.get("titulo")
        url = row.get("url") or row.get("link")
        if not isinstance(title, str) or not title.strip():
            return {"status": "parser_drift"}
        if not isinstance(url, str) or not url.startswith("https://") or not urlsplit(url).hostname:
            url = None
        price = row.get("price_toman") if currency == "TOMAN" else row.get("selling_price", row.get("price"))
        if isinstance(price, dict) and "selling_price" in price:
            row = {**row, "currency": price.get("currency") or currency}
            price = price["selling_price"]
        if isinstance(price, dict) and type(price.get("amount")) is int and type(price.get("divisor")) is int and price["divisor"] > 0:
            row = {**row, "currency": price.get("currency_code")}
            price = price["amount"] / price["divisor"]
        offers.append({"title": title[:350], "url": url, "currency": row.get("currency") or currency,
                       "price": price if type(price) in (float, int) else None,
                       "price_label": price[:80] if isinstance(price, str) else None, "rankable": False})
    return {"status": "ok", "count": len(offers), "offers": offers}


def search(platform, country, query, limit, *, local=False):
    from .. import external

    sites = SITES[platform]
    if not country and len(sites) == 1:
        country = next(iter(sites))
    if country not in sites:
        return {"platform": platform, "status": "country_required", "countries": list(sites)}
    site = sites[country]
    market = {"platform": platform, "region": country, "currency": site["currency"]}
    binding = local_binding(platform, country) if local else None
    if binding:
        tool = LOCAL[platform, country][1]
        try:
            arguments = _local_args(platform, query, limit)
            result = external.call_tool(binding, tool, arguments, timeout=15)
            if platform == "keepa":
                data = result.get("data")
                if result.get("is_error") or not isinstance(data, dict) or data.get("error") or data.get("errors"):
                    return {**market, "status": "unavailable"}
                history = next((data[key] for key in ("history", "priceHistory", "prices") if isinstance(data.get(key), list)), None)
                if history is None:
                    return {**market, "status": "parser_drift"}
                return {**market, "status": "history", "asin": query, "history": history}
            return {**market, **_offers(result, site["currency"], limit)}
        except external.ExternalMCPError:
            return {**market, "status": "unavailable"}
        except ValueError as exc:
            return {**market, "status": "invalid_input", "error": str(exc)}
    provider = hosted(platform, country)
    if enabled(provider):
        try:
            result = _hosted_search(provider, platform, country, query, limit)
            return {**market, **_offers(result, site["currency"], limit)}
        except (external.ExternalMCPError, ValueError):
            return {**market, "status": "unavailable"}
    url = site["url"]
    manual = not url.endswith("=")
    return {**market, "status": "desktop_required", "requires_user_action": True, "limit": limit,
            "query": query, "manual_search": manual,
            "browser_session_start": {"runtime": "desktop", "profile_id": f"marketplace-{platform}-{country.lower()}",
                                      "url": url if manual else url + quote(query, safe="")},
            "guidance": "Ask permission first. If manual_search, enter query in the storefront. Verify location, "
                        "units, currency and minimum quantity. Never buy, contact sellers or export credentials."}
