"""Store-specific contracts in ru-marketplace-mcp 3.1.2."""

import re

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


ADDITIONAL = {
    "groceries": {
        "magnit": "Магнит", "perekrestok": "Перекрёсток", "vkusvill": "ВкусВилл", "lenta": "Лента",
        "auchan": "Ашан", "metro": "METRO", "dixy": "Дикси", "globus": "Глобус", "av": "Азбука вкуса",
    },
    "electronics": {
        "citilink": "Ситилинк", "mvideo": "М.Видео", "eldorado": "Эльдорадо", "onlinetrade": "ОнлайнТрейд",
        "regard": "Регард", "kns": "KNS", "nix": "НИКС", "compday": "CompDay", "bit28": "28bit",
    },
    "pharmacy": {"eapteka": "ЕАПТЕКА", "uteka": "Ютека", "zdravcity": "Здравсити"},
    "home": {
        "lemanapro": "Лемана ПРО", "petrovich": "Петрович", "vseinstrumenti": "ВсеИнструменты",
        "maxidom": "Максидом", "baucenter": "Бауцентр", "domlenta": "Дом Лента",
    },
    "fashion": {"lamoda": "Lamoda"}, "beauty": {"goldapple": "Золотое Яблоко"},
    "digital": {"ggsel": "GGSEL", "playerok": "Playerok", "wmcentre": "WMcentre"},
    "retail": {"megamarket": "Мегамаркет", "priceru": "Price.ru"}, "books": {"chitaigorod": "Читай-город"},
    "real_estate": {"cian": "ЦИАН"}, "classifieds": {"youla": "Юла"}, "kids": {"detmir": "Детский мир"},
}
for stores in ADDITIONAL.values():
    for store in stores:
        SEARCH[store] = (f"{store}-mcp", "detmir_category" if store == "detmir" else f"{store}_search")


def valid_input(platform, query):
    if platform == "cian":
        return bool(re.fullmatch(r"(?:rent|sale|daily):[0-9]{1,9}", query))
    if platform == "detmir":
        return bool(re.fullmatch(r"[a-z0-9_-]{1,80}", query))
    return True


def listing(platform: str, item: dict) -> dict:
    row = dict(item)
    if platform == "wildberries":
        row.update(id=item.get("nm_id"), rating=item.get("review_rating"))
    elif platform == "taobao":
        row.update(price=item.get("price_cny"), currency="CNY", seller=item.get("shop_name"))
    elif platform == "yandex_eda":
        row.update(id=item.get("card_handle") or item.get("product_id"), seller=item.get("store_title"))
    return row
