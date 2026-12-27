import json
from pathlib import Path

from marketplace_mcp import plati

FIXTURE = Path(__file__).parent / "fixtures" / "plati_steam_page1.json"


def _page_bytes(items, totalpages=1):
    return json.dumps(
        {"Pagenum": 1, "Pagesize": len(items), "Totalpages": totalpages, "items": items}
    ).encode()


def test_parse_item_maps_fields_and_builds_url():
    raw = {"id": 3245484, "name": "X", "price_rur": "22", "seller_id": 7,
           "seller_name": "S", "seller_rating": "36299.06", "numsold": 458382}
    offer = plati.parse_item(raw)
    assert offer.id == 3245484
    assert offer.price_rub == 22.0
    assert offer.numsold == 458382
    assert offer.url == "https://plati.market/itm/3245484"


def test_parse_item_skips_record_without_id_or_name():
    assert plati.parse_item({"name": "no id"}) is None
    assert plati.parse_item({"id": 1, "name": ""}) is None


def test_zero_or_missing_price_becomes_none():
    offer = plati.parse_item({"id": 5, "name": "n", "price_rur": 0})
    assert offer.price_rub is None


def test_fixture_parses_real_page():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    offers = [plati.parse_item(i) for i in data["items"]]
    assert len(offers) == 5
    assert all(o is not None and o.price_rub is not None for o in offers)


def test_iter_offers_dedupes_across_pages_and_stops_at_last_page():
    # страница 1 и 2 содержат один и тот же id: дубль должен отброситься
    p1 = [{"id": 1, "name": "a", "price_rur": 10}, {"id": 2, "name": "b", "price_rur": 20}]
    p2 = [{"id": 2, "name": "b", "price_rur": 20}, {"id": 3, "name": "c", "price_rur": 30}]
    pages = {1: _page_bytes(p1, totalpages=2), 2: _page_bytes(p2, totalpages=2)}
    calls = []

    def opener(url):
        page = int(url.split("pagenum=")[1].split("&")[0])
        calls.append(page)
        return pages.get(page, _page_bytes([], totalpages=2))

    result = list(plati.iter_offers("steam", max_pages=10, opener=opener, pause_sec=0))
    assert [o.id for o in result] == [1, 2, 3]
    assert calls == [1, 2]  # за последней страницей не ходим


def test_short_query_returns_nothing_without_network():
    def opener(url):
        raise AssertionError("сеть не должна вызываться для короткого запроса")

    assert list(plati.iter_offers("ab", opener=opener)) == []


def test_empty_page_stops_iteration():
    def opener(url):
        return _page_bytes([], totalpages=5)

    assert list(plati.iter_offers("steam", max_pages=3, opener=opener, pause_sec=0)) == []


PRODUCT_FIX = Path(__file__).parent / "fixtures" / "plati_product_2403272.json"
REVIEWS_FIX = Path(__file__).parent / "fixtures" / "plati_reviews_2403272_p1.json"


def test_parse_product_reads_details_and_description():
    data = json.loads(PRODUCT_FIX.read_text(encoding="utf-8"))
    p = plati.parse_product(data)
    assert p is not None
    assert p.id == 2403272
    assert p.name == "Steam Games Pack Global"
    assert p.price == 0.72 and p.currency == "USD"
    assert p.seller_id == 712466 and p.seller_name == "MarketDeals"
    assert p.sales == 667198
    assert p.good_reviews == 737 and p.bad_reviews == 19
    assert p.description and "STEAM GAMES PACK" in p.description
    assert "<" not in p.description  # HTML превращён в текст
    assert p.url == "https://plati.market/itm/2403272"
    assert p.images


def test_parse_product_without_id_or_name_returns_none():
    assert plati.parse_product({}) is None
    assert plati.parse_product({"product": {"id": 1}}) is None


def test_parse_reviews_reads_totals_and_items():
    data = json.loads(REVIEWS_FIX.read_text(encoding="utf-8"))
    page = plati.parse_reviews(data)
    assert page.total == 756
    assert page.total_good == 737 and page.total_bad == 19
    assert page.total_pages == 152
    assert len(page.reviews) == 5
    first = page.reviews[0]
    assert first.type == "good" and first.text and first.date


def test_fetch_product_and_reviews_build_urls_from_fixtures():
    calls = []

    def opener(url):
        calls.append(url)
        if "/products/" in url:
            return PRODUCT_FIX.read_bytes()
        return REVIEWS_FIX.read_bytes()

    p = plati.fetch_product(2403272, opener)
    assert p.id == 2403272
    assert "api.digiseller.com/api/products/2403272/data" in calls[0]
    page = plati.fetch_reviews(2403272, 712466, rows=5, opener=opener)
    assert page.total == 756
    assert "seller_id=712466" in calls[1] and "product_id=2403272" in calls[1]


GAMES_FIX = Path(__file__).parent / "fixtures" / "plati_games.xml"
BLOCK_FIX = Path(__file__).parent / "fixtures" / "plati_category_block.html"


def test_parse_games_xml_builds_categories_and_dedupes():
    cats = plati.parse_games_xml(GAMES_FIX.read_text(encoding="utf-8"))
    assert len(cats) == 8
    first = cats[0]
    assert first.id == 1267 and first.slug == "chatgpt"
    assert first.name == "Chatgpt"
    assert first.url == "https://plati.market/games/chatgpt/1267/"
    assert len({c.id for c in cats}) == len(cats)


def test_search_categories_filters_by_substring():
    data = GAMES_FIX.read_bytes()

    def opener(url):
        assert url == plati.GAMES_SITEMAP_URL
        return data

    found = plati.search_categories("the last", opener=opener)
    assert len(found) == 1 and found[0].id == 1284
    assert plati.search_categories("zzz-no-such", opener=opener) == []


def test_search_categories_empty_query_respects_limit():
    data = GAMES_FIX.read_bytes()
    found = plati.search_categories("", limit=3, opener=lambda url: data)
    assert len(found) == 3


def test_parse_category_items_reads_price_seller_and_url():
    offers = plati.parse_category_items(BLOCK_FIX.read_text(encoding="utf-8"))
    assert len(offers) == 3
    first = offers[0]
    assert first.id == 5912754
    assert first.price_rub == 499.0
    assert first.seller_name == "SiberiaPlay"
    assert first.url == (
        "https://plati.market/itm/"
        "autodelivery-24-7-chat-gpt-6-3-plus-pro-go-activation-code-1-month/5912754"
    )
    assert "[АВТОВЫДАЧА" in first.name


def test_parse_category_items_skips_card_without_id():
    assert plati.parse_category_items('<li class="section-list__item"><span>x</span></li>') == []


def test_fetch_category_lots_builds_url_and_reads_total():
    calls = []

    def opener(url):
        calls.append(url)
        return BLOCK_FIX.read_bytes()

    total, offers = plati.fetch_category_lots(1267, id_c=10973, page=1, rows=24, opener=opener)
    assert total == 136
    assert len(offers) == 3
    assert "id_cb=1267" in calls[0] and "id_c=10973" in calls[0]
    assert "page=1" in calls[0] and "rows=24" in calls[0]


def test_parse_price_variants():
    assert plati._parse_price("499\u00a0₽") == 499.0
    assert plati._parse_price("1 234,50 ₽") == 1234.5
    assert plati._parse_price("—") is None
    assert plati._parse_price(None) is None


def test_parse_periods_rub_and_usd():
    product = {
        "prices": {"initial": {"RUB": 123.0, "USD": 1.49}},
        "options": [
            {"type": "radio", "variants": [
                {"text": "1 МЕСЯЦ Premium", "modify": "", "modify_value": 0.0, "modify_type": ""},
                {"text": "3 МЕСЯЦ Premium", "modify": "+400 RUB", "modify_value": 400.0, "modify_type": "RUB"},
                {"text": "12 МЕСЯЦ Premium", "modify": "+1400 RUB", "modify_value": 1400.0, "modify_type": "RUB"},
            ]},
            {"type": "text", "variants": [{"text": "e-mail"}]},
        ],
    }
    base, periods = plati.parse_periods(product)
    assert base == 123.0
    assert [p.months for p in periods] == [1.0, 3.0, 12.0]
    assert periods[0].price_rub == 123.0
    assert periods[2].price_rub == 1523.0


def test_parse_periods_usd_modifier_converted_to_rub():
    product = {
        "prices": {"initial": {"RUB": 132.47, "USD": 1.6}},
        "options": [{"type": "radio", "variants": [
            {"text": "12 MONTHS STANDARD", "modify": "+15 USD", "modify_value": 15.0, "modify_type": "USD"},
        ]}],
    }
    base, periods = plati.parse_periods(product)
    assert base == 132.47
    assert len(periods) == 1
    # (1.6 + 15) * (132.47 / 1.6) ≈ 1374.4
    assert abs(periods[0].price_rub - 1374.4) < 1.0


def test_parse_options_uses_default_price_and_usd_rate():
    # Каталог plati показывает prices.initial («от 414 ₽»), но надбавки опций
    # считаются от prices.default — реальная цена варианта выше.
    product = {
        "prices": {
            "initial": {"RUB": 413.97, "USD": 5.0},
            "default": {"RUB": 470.22, "USD": 5.0},
        },
        "options": [{
            "id": 1, "label": "Выберите тип доступа", "type": "radio", "required": 1,
            "variants": [
                {"value": 10, "text": "ChatGPT PLUS + CODEX | 1 Месяц", "default": 0,
                 "modify": "+18 USD", "modify_value": 18.0, "modify_type": "USD"},
                {"value": 11, "text": "ChatGPT PLUS | Общий аккаунт | 1 Месяц", "default": 1,
                 "modify": "", "modify_value": 0.0, "modify_type": ""},
            ],
        }],
    }
    groups = plati.parse_options(product)
    assert len(groups) == 1
    group = groups[0]
    assert group.required is True and group.option_id == 1
    plus, base = group.variants
    assert base.is_default is True and plus.is_default is False
    assert abs(base.price_rub - 470.22) < 0.01
    assert abs(plus.price_rub - 2163.0) < 1.0  # (5 + 18) * (470.22 / 5)


def test_find_period_exact_and_nearest():
    periods = (
        plati.PlatiPeriod(label="1 МЕСЯЦ", months=1.0, price_rub=123.0, modify=""),
        plati.PlatiPeriod(label="3 МЕСЯЦ", months=3.0, price_rub=523.0, modify=""),
        plati.PlatiPeriod(label="12 МЕСЯЦ", months=12.0, price_rub=1523.0, modify=""),
    )
    assert plati.find_period(periods, 12).price_rub == 1523.0
    assert plati.find_period(periods, 6).months == 3.0  # ближайший к 6 — 3
    assert plati.find_period(periods, None) is None
    assert plati.find_period((), 12) is None


def _product_bytes(base, variants, pid=1):
    return json.dumps({
        "product": {
            "id": pid, "name": f"Spotify Premium {pid}", "price": base, "currency": "RUB",
            "prices": {"initial": {"RUB": base, "USD": 1.6}},
            "options": [{"type": "radio", "variants": variants}],
        }
    }).encode()


def test_search_period_offers_picks_period_price_and_sorts():
    page = _page_bytes([
        {"id": 1, "name": "Spotify 12m cheap", "price_rur": 132},
        {"id": 2, "name": "Spotify 12m pricy", "price_rur": 132},
        {"id": 3, "name": "Spotify no 12m", "price_rur": 132},
    ], totalpages=1)

    def twelve(price, pid):
        return _product_bytes(132.0, [{
            "text": "12 МЕСЯЦ", "modify": f"+{price - 132} RUB",
            "modify_value": price - 132, "modify_type": "RUB",
        }], pid=pid)

    products = {
        1: twelve(1374.0, 1),
        2: twelve(2000.0, 2),
        3: _product_bytes(132.0, [], pid=3),
    }

    def opener(url):
        if "products/" in url:
            pid = int(url.split("products/")[1].split("/")[0])
            return products[pid]
        return page

    found = plati.search_period_offers("spotify", 12, max_pages=1, enrich=10,
                                       opener=opener, pause_sec=0)
    assert [r.offer.id for r in found] == [1, 2]  # без 12 мес — отброшен
    assert found[0].months == 12.0 and found[0].period_price_rub == 1374.0
    assert found[1].period_price_rub == 2000.0


def test_search_period_offers_respects_enrich_cap():
    page = _page_bytes([
        {"id": 1, "name": "a", "price_rur": 132},
        {"id": 2, "name": "b", "price_rur": 132},
    ], totalpages=1)
    seen = []

    def opener(url):
        if "products/" in url:
            pid = int(url.split("products/")[1].split("/")[0])
            seen.append(pid)
            return _product_bytes(132.0, [{
                "text": "12 МЕСЯЦ", "modify": "+100 RUB",
                "modify_value": 100.0, "modify_type": "RUB",
            }], pid=pid)
        return page

    plati.search_period_offers("spotify", 12, max_pages=1, enrich=1,
                               opener=opener, pause_sec=0)
    assert seen == [1]  # обогащаем только первый товар
