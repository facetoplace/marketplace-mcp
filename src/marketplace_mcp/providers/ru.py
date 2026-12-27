"""Store-specific contracts in ru-marketplace-mcp 3.1.2."""

PROXY_ENV = {
    "ozon": "OZON_PROXY",
    "wildberries": "WB_PROXY",
    "avito": "AVITO_PROXY",
    "yandex_market": "YANDEX_PROXY",
    "yandex_lavka": "LAVKA_PROXY",
    "yandex_eda": "YANDEX_EDA_PROXY",
}

SEARCH = {
    "ozon": ("ozon-mcp", "ozon_search"),
    "wildberries": ("wb-mcp", "wb_search"),
    "yandex_market": ("yandex-mcp", "yandex_search"),
    "avito": ("avito-mcp", "avito_search"),
    "yandex_lavka": ("lavka-mcp", "lavka_search"),
    "pyaterochka": ("pyaterochka-mcp", "pyaterochka_search"),
    "yandex_eda": ("yandex-eda-mcp", "yandex_eda_search"),
    "dns": ("dns-mcp", "dns_search"),
    "apteka": ("apteka-mcp", "apteka_search"),
    "taobao": ("taobao-mcp", "taobao_search"),
    "aliexpress": ("aliexpress-mcp", "aliexpress_search"),
}


def listing(platform: str, item: dict) -> dict:
    row = dict(item)
    if platform == "wildberries":
        row.update(id=item.get("nm_id"), rating=item.get("review_rating"))
    elif platform == "taobao":
        row.update(price=item.get("price_cny"), currency="CNY", seller=item.get("shop_name"))
    elif platform == "yandex_eda":
        row.update(id=item.get("card_handle") or item.get("product_id"), seller=item.get("store_title"))
    return row
