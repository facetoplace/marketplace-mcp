"""Реестр площадок: описание для агентов.

Реестр объединяет два вида площадок:

  - **встроенные** — адаптеры, которые живут в этом проекте (plati, funpay);
  - **внешние MCP** — чужие marketplace-MCP, подключённые через
    ``config/external_servers.json`` (см. ``external.py``).

Агент видит площадки через инструменты ``list_platforms`` и ``platform_info``:
что доступно, какой тип доступа и авторизации, какие лимиты, какой источник
взят за основу и в каком площадка статусе.
"""

from __future__ import annotations

from . import external
from .providers import japan, world

# Встроенные адаптеры: метаданные площадок, которые обслуживает этот сервер.
NATIVE_PLATFORMS: dict[str, dict] = {
    "plati": {
        "id": "plati",
        "title": "plati.market",
        "region": "RU/global",
        "currency": "RUB",
        "access": "scraper",
        "auth": "none",
        "kind": "native",
        "capabilities": ["search", "details", "options", "reviews", "categories",
                         "category_lots", "period_offers", "compare"],
        "limits": "поиск до 100 на страницу, до 10 страниц за вызов; enrich до 60 товаров",
        "source": "собственный адаптер (search.ashx + digiseller api + games.xml)",
        "status": "stable",
        "notes": "каталог показывает цену «от»; реальная цена варианта — в plati_lot_options",
    },
    "funpay": {
        "id": "funpay",
        "title": "FunPay",
        "region": "RU/global",
        "currency": "RUB",
        "access": "scraper",
        "auth": "none",
        "kind": "native",
        "capabilities": ["search", "details", "reviews", "categories", "category_lots",
                         "chips", "gold", "compare"],
        "limits": "пауза ≥1,5 c, один повтор на 429, кэш разделов 30 мин",
        "source": "собственный адаптер + funpayparsers",
        "status": "stable",
        "notes": "поиск находит разделы по названию игры, не по названию лота",
    },
}


for store, (title, source) in japan.STORES.items():
    desktop = store == "rakuten"
    NATIVE_PLATFORMS[store] = {
        "id": store, "title": title, "region": "JP", "currency": "JPY", "kind": "native",
        "access": "desktop" if desktop else "catalog", "auth": "none", "status": "experimental",
        "capabilities": ["search"], "source": source, "categories": list(japan.PAGES.get(store, {})),
        "limits": "Browser handoff only" if desktop else "First category page; no branch inventory",
    }


for store, sites in world.SITES.items():
    example = next(iter(sites.values()))
    NATIVE_PLATFORMS[store] = {
        "id": store, "title": example["title"], "region": "/".join(sites), "kind": "native",
        "currency": example["currency"] if len(sites) == 1 else "varies", "status": "experimental",
        "access": "desktop_or_opt_in_mcp", "capabilities": ["search"], "source": example["url"],
        "markets": {code: site["currency"] for code, site in sites.items()},
    }


def native_platforms() -> list[dict]:
    return [dict(v) for v in NATIVE_PLATFORMS.values()]


def _external_platform(server: external.ExternalServer) -> dict:
    capabilities = ["tools"]
    roles = server.roles or {}
    for role, cap in (("search", "search"), ("details", "details"),
                      ("categories", "categories"), ("reviews", "reviews")):
        if role in roles or role == "search":
            capabilities.append(cap)
    return {
        "id": server.platform or server.id,
        "title": server.title or server.id,
        "region": server.region or "",
        "currency": server.currency or "",
        "access": server.access,
        "auth": "external",
        "kind": "external_mcp",
        "transport": server.transport,
        "enabled": server.enabled,
        "capabilities": sorted(set(capabilities)),
        "roles": dict(roles),
        "source": f"external MCP: {server.module or server.id}",
        "status": "enabled" if server.enabled else "disabled",
        "notes": server.notes or "подключён как внешний MCP; возможностей — по его инструментам",
    }


def external_platforms(config_path: str | None = None) -> list[dict]:
    try:
        servers = external.load_servers(config_path)
    except external.ExternalMCPError:
        return []
    return [_external_platform(binding) for binding in servers if not binding.id.startswith("local_")]


def all_platforms(config_path: str | None = None, include_external: bool = True) -> list[dict]:
    platforms = native_platforms()
    if include_external:
        platforms += external_platforms(config_path)
    return platforms


def platform_info(platform_id: str, config_path: str | None = None) -> dict | None:
    key = (platform_id or "").strip().lower()
    for platform in all_platforms(config_path, include_external=True):
        if str(platform.get("id", "")).lower() == key:
            return platform
    return None
