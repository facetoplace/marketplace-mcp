"""Regional buyer catalog shared by stdio and the signed Ecosystem provider."""

from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path
from threading import BoundedSemaphore

from . import external
from .providers import ebay, japan, ru, world


PLATFORMS = tuple(sorted({"plati", "funpay", "ebay", *ru.SEARCH, *japan.STORES, *world.SITES}))
COUNTRIES = tuple(sorted({"RU", "CN", "JP", *ebay.SITES, *(code for sites in world.SITES.values() for code in sites)}))
RU = {
    "plati": ("Plati", "digital"), "funpay": ("FunPay", "digital"),
    "yandex_market": ("Яндекс Маркет", "retail electronics"), "yandex_eda": ("Яндекс Еда", "groceries"),
    "yandex_lavka": ("Яндекс Лавка", "groceries"), "pyaterochka": ("Пятёрочка", "groceries"),
    "wildberries": ("Wildberries", "retail fashion"), "ozon": ("Ozon", "retail electronics"),
    "avito": ("Avito", "classifieds resale"), "aliexpress": ("AliExpress RU", "retail"),
    "dns": ("DNS", "electronics"), "apteka": ("Apteka.ru", "pharmacy"),
}
for group, stores in ru.ADDITIONAL.items():
    RU.update({key: (title, group) for key, title in stores.items()})

DESKTOP = {"ozon", "wildberries", "avito", "pyaterochka", "dns", "apteka", "aliexpress", "taobao"}
INPUTS = {"cian": "deal:region, e.g. rent:1, daily:2 or sale:1", "detmir": "category alias, e.g. pups",
          "keepa": "US ASIN, not a current offer", "facebook_marketplace": "City, ST:query"}
WORKERS = 6
PAGE_TIMEOUT = 20
_pool = ThreadPoolExecutor(max_workers=WORKERS, thread_name_prefix="market-region")
_slots = BoundedSemaphore(WORKERS)


def _submit(*args):
    if not _slots.acquire(blocking=False):
        return None
    try:
        job = _pool.submit(_one, *args)
    except RuntimeError:
        _slots.release()
        return None
    job.add_done_callback(lambda completed: _slots.release())
    return job


def markets_for(platform):
    if platform in world.SITES:
        return world.SITES[platform].keys()
    if platform == "ebay":
        return ebay.SITES.keys()
    if platform in japan.STORES:
        return ("JP",)
    return ("CN",) if platform == "taobao" else ("RU",)


def _catalog(local, include_external):
    active = set()
    if include_external:
        for binding in external.load_servers():
            module = "ebay" if binding.id == "ebay" else "ru"
            if binding.enabled and binding.module == module and Path(binding.command).is_file():
                active.add(binding.id)
    for key, (title, groups) in RU.items():
        if key in ("plati", "funpay"):
            mode = "native"
        elif not include_external:
            continue
        elif key in DESKTOP:
            mode = "desktop"
        else:
            mode = "module" if key in active else "not_configured"
        yield key, title, "RU", "RUB", groups.split(), mode
    if include_external:
        yield "taobao", "Taobao / Tmall", "CN", "CNY", ["retail"], "desktop"
        for code, (_, currency) in ebay.SITES.items():
            mode = "module" if code == "US" and "ebay" in active else "desktop"
            yield "ebay", "eBay", code, currency, ["retail", "resale", "electronics"], mode
    for key, (title, _) in japan.STORES.items():
        if key == "rakuten":
            yield key, title, "JP", "JPY", ["retail", "electronics"], "desktop"
        else:
            yield key, title, "JP", "JPY", ["groceries", "convenience"], "catalog"
    for key, sites in world.SITES.items():
        for code, site in sites.items():
            mode = "desktop"
            provider = world.hosted(key, code)
            if include_external and world.enabled(provider):
                mode = "module" if provider == "india" else "hosted_mcp"
            if local and include_external and world.local_binding(key, code):
                mode = "local_mcp"
            yield key, site["title"], code, site["currency"], site["categories"], mode


def list_platforms(country=None, category=None, *, local=False, include_external=True):
    country = country.strip().upper() if country is not None else None
    category = category.strip().lower() if category is not None else None
    rows = []
    for key, title, code, currency, groups, mode in _catalog(local, include_external):
        if (country is not None and country != code) or (category is not None and category not in groups):
            continue
        row = {"id": key, "title": title, "country": code, "currency": currency, "categories": groups,
               "mode": mode, "enabled": mode != "not_configured"}
        if key in INPUTS:
            row["input"] = INPUTS[key]
        if key in japan.PAGES:
            row["jp_categories"] = list(japan.PAGES[key])
        rows.append(row)
    rows.sort(key=lambda row: (row["country"], not row["enabled"], row["mode"] == "desktop"))
    return {"count": len(rows), "platforms": rows}


def list_regions(*, local=False):
    markets = {}
    for row in list_platforms(local=local)["platforms"]:
        country = row["country"]
        item = markets.setdefault(country, {"country": country, "categories": set(), "currencies": set(), "modes": {}})
        item["categories"].update(row["categories"])
        item["currencies"].add(row["currency"])
        mode = row["mode"]
        item["modes"][mode] = item["modes"].get(mode, 0) + 1
    for item in markets.values():
        for field in ("categories", "currencies"):
            item[field] = sorted(item[field])
    return {"count": len(markets), "regions": list(markets.values())}


def _one(row, query, limit, jp_category, local):
    from .ecosystem_provider import Search, search

    key = row["id"]
    selection = {"platform": key, "country": row["country"], "query": query, "limit": limit}
    if key in japan.PAGES and jp_category is not None:
        selection["jp_category"] = jp_category
    try:
        args = Search.model_validate(selection)
    except ValueError:
        return {"platform": key, "status": "invalid_input"}
    if local and row["mode"] == "local_mcp":
        return {"platform": key, "status": "explicit_search_required",
                "guidance": "Confirm private provider use before calling search_marketplace for this platform."}
    return search(**args.model_dump())


def search_region(country, category, query, limit=3, offset=0, jp_category=None, *, local=False):
    if not country.strip() or not category.strip() or not 1 <= len(query.strip()) <= 150 or not 1 <= limit <= 10 or offset < 0:
        return {"status": "invalid_input", "results": []}
    rows = list_platforms(country, category, local=local)["platforms"]
    enabled = [row for row in rows if row["enabled"]]
    batch = enabled[offset:offset + 3]
    jobs = [_submit(row, query, limit, jp_category, local) for row in batch]
    done, pending = wait([job for job in jobs if job is not None], timeout=PAGE_TIMEOUT)
    for job in pending:
        job.cancel()
    results = []
    for row, job in zip(batch, jobs):
        if job is None:
            results.append({"platform": row["id"], "status": "busy"})
        elif job not in done or job.cancelled() or job.exception():
            results.append({"platform": row["id"], "status": "timeout" if job not in done else "unavailable"})
        else:
            results.append(job.result())
    if not rows:
        status = "no_sources"
    elif not enabled:
        status = "not_configured"
    elif not batch:
        status = "end"
    else:
        status = "complete" if all(row["status"] in ("ok", "desktop_required", "history") for row in results) else "partial"
    return {"country": country.strip().upper(), "category": category.strip().lower(), "status": status,
            "results": results, "not_configured": [row["id"] for row in rows if not row["enabled"]],
            "next_offset": offset + len(batch) if offset + len(batch) < len(enabled) else None}
