import json
import tempfile
import time
import urllib.error
from pathlib import Path
from unittest import mock

from marketplace_mcp import funpay

FIX = Path(__file__).parent / "fixtures"


class FakeHttp:
    def __init__(self):
        self.posts = []
        self.gets = []

    def post_form(self, url, data):
        self.posts.append((url, data))
        return (FIX / "funpay_promo_steam.html").read_text(encoding="utf-8")

    def get(self, url):
        self.gets.append(url)
        return (FIX / "funpay_category_5offers.html").read_text(encoding="utf-8")


def test_parse_categories_reads_game_and_subcategories():
    html = (FIX / "funpay_promo_steam.html").read_text(encoding="utf-8")
    cats = funpay.parse_categories(html)
    steam = [c for c in cats if c.game == "Steam"]
    assert len(steam) >= 8
    keys = [c for c in steam if c.id == 1008]
    assert keys and keys[0].name == "Ключи"
    assert keys[0].url == "https://funpay.com/lots/1008/"


def test_parse_categories_dedupes_ids():
    html = (
        '<div class="promo-game-item"><div class="game-title"><a>G</a></div>'
        '<ul><li><a href="https://funpay.com/lots/5/">A</a></li>'
        '<li><a href="https://funpay.com/lots/5/">A again</a></li></ul></div>'
    )
    assert [c.id for c in funpay.parse_categories(html)] == [5]


def test_parse_offers_reads_rub_price_seller_and_title():
    html = (FIX / "funpay_category_5offers.html").read_text(encoding="utf-8")
    offers = funpay.parse_offers(html, "Ключи")
    assert len(offers) == 5
    first = offers[0]
    assert first.id == 58220529
    assert "Hello Neighbor 2" in first.title
    assert first.price_rub is not None and first.price_rub > 0
    assert first.seller_rating == 5
    assert first.seller_reviews == 6802
    assert first.category == "Ключи"
    assert first.url == "https://funpay.com/lots/offer?id=58220529"


def test_matches_query_requires_all_words_case_insensitive():
    assert funpay.matches_query("HELLO neighbor 2 for Russia", "hello neighbor")
    assert not funpay.matches_query("Hello Neighbor", "hello gta")
    assert not funpay.matches_query("anything", "a")  # слова короче 2 не учитываются, пусто


def test_search_offers_takes_all_category_lots_without_text_filter():
    # запрос совпадает с разделом, поэтому без contains берём все лоты раздела
    http = FakeHttp()
    result = funpay.search_offers("steam", http, cache_dir=None, max_categories=1)
    assert http.posts and http.posts[0][1] == {"query": "steam"}
    assert len(http.gets) == 1  # только один раздел
    assert len(result) == 5


def test_search_offers_optional_contains_filters_titles():
    http = FakeHttp()
    result = funpay.search_offers("steam", http, cache_dir=None, max_categories=1,
                                  contains="hello neighbor")
    assert result and all("hello neighbor" in o.title.lower() for o in result)
    assert len(result) < 5


def test_search_offers_short_query_makes_no_request():
    http = FakeHttp()
    assert funpay.search_offers("a", http) == []
    assert http.posts == []


def test_cache_roundtrip_and_ttl():
    offers = funpay.parse_offers(
        (FIX / "funpay_category_5offers.html").read_text(encoding="utf-8"), "Ключи"
    )
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        funpay.save_cached(d, 1008, offers, now=1000.0)
        fresh = funpay.load_cached(d, 1008, now=1000.0 + 60)
        assert fresh is not None and [o.id for o in fresh] == [o.id for o in offers]
        stale = funpay.load_cached(d, 1008, now=1000.0 + funpay.CACHE_TTL_SEC + 1)
        assert stale is None


def test_429_is_retried_once_then_raises():
    err = urllib.error.HTTPError("u", 429, "Too Many", {}, None)
    http = funpay.UrllibHttp(min_interval=0)
    with mock.patch("urllib.request.urlopen", side_effect=err), \
            mock.patch("time.sleep") as sleep:
        try:
            http.get("https://funpay.com/lots/1008/")
        except funpay.FunPayRateLimited:
            pass
        else:
            raise AssertionError("ожидали FunPayRateLimited")
        assert sleep.called


def test_promo_json_wrapper_is_unwrapped_by_post_form():
    payload = json.dumps({"html": "<div>x</div>"}).encode()

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return payload

    with mock.patch("urllib.request.urlopen", return_value=Resp()):
        html = funpay.UrllibHttp(min_interval=0).post_form(funpay.PROMO_URL, {"query": "x"})
    assert html == "<div>x</div>"


def test_parse_offer_details_reads_fields_price_seller_and_reviews():
    html = (FIX / "funpay_offer_71211460.html").read_text(encoding="utf-8")
    d = funpay.parse_offer_details(html, 71211460)
    assert d.id == 71211460
    assert d.url == "https://funpay.com/lots/offer?id=71211460"
    assert d.game == "Outlast 2"
    assert d.fields["Название игры"] == "Outlast 2"
    assert d.description  # непустое описание
    assert d.price_rub == 544.96
    assert d.seller_id == 15417128
    assert d.auto_delivery is False
    assert len(d.reviews) == 25
    first = d.reviews[0]
    assert first.text and first.date and first.item
    assert first.rating in (1, 2, 3, 4, 5)


def test_parse_offer_details_flags_auto_delivery_and_empty_page():
    d = funpay.parse_offer_details('<div class="param-list"></div><i class="auto-dlv-icon"></i>', 1)
    assert d.auto_delivery is True
    assert d.reviews == []
    assert d.description is None
    assert d.price_rub is None


def test_guarantee_extraction_and_days():
    assert funpay.extract_guarantee("ГАРАНТИЯ 6Ч") == "6 ч"
    assert funpay.extract_guarantee("Полная гарантия на весь период (30 дней)") == "30 дней"
    assert funpay.extract_guarantee("Гарантия навсегда") == "бессрочная"
    assert funpay.extract_guarantee("5 ч") is None
    assert funpay._guarantee_days("6 ч") == 0.25
    assert funpay._guarantee_days("30 дней") == 30


def test_parse_offer_details_detects_guarantee_mismatch():
    # Заголовок (краткое описание) обещает 6Ч, подробное — 30 дней.
    html = (
        '<div class="param-list">'
        '<div class="param-item"><h5>Тип подписки</h5><div>Business</div></div>'
        '<div class="param-item"><h5>Краткое описание</h5>'
        '<div>ChatGPT BUSINESS | НА 30 ДНЕЙ | ЛИЧНЫЙ | ГАРАНТИЯ 6Ч</div></div>'
        '<div class="param-item"><h5>Подробное описание</h5>'
        '<div>Полная гарантия и поддержка на весь заявленный период (30 дней).</div></div>'
        '</div>'
    )
    d = funpay.parse_offer_details(html, 84827317)
    assert d.title and "ГАРАНТИЯ 6Ч" in d.title
    assert d.subscription_type == "Business"
    assert d.guarantee_title == "6 ч"
    assert d.guarantee == "30 дней"
    assert d.guarantee_mismatch is True


def test_decode_price_guard_is_tolerant():
    import base64

    assert funpay._decode_price_guard(None) == {}
    assert funpay._decode_price_guard("not-base64!!") == {}
    raw = base64.b64encode(b"rub:1.5|usd:0.02").decode()
    assert funpay._decode_price_guard(raw) == {"rub": 1.5, "usd": 0.02}


def test_fetch_offer_details_uses_http_get():
    class H:
        def get(self, url):
            assert url == "https://funpay.com/lots/offer?id=42"
            return '<div class="param-list"></div>'

    d = funpay.fetch_offer_details(42, H())
    assert d.id == 42


def test_category_lots_fetches_by_id_and_names_category():
    http = FakeHttp()
    offers = funpay.category_lots(1008, http)
    assert http.gets == ["https://funpay.com/lots/1008/"]
    assert len(offers) == 5
    assert all(o.category == "Раздел 1008" for o in offers)


def test_parse_chip_categories_from_home():
    html = (FIX / "funpay_chips_home.html").read_text(encoding="utf-8")
    cats = funpay.parse_chip_categories(html)
    assert cats, "категории валюты не найдены"
    ids = [c.id for c in cats]
    assert len(ids) == len(set(ids)), "дубли id не убраны"
    assert all(c.id > 0 and c.name for c in cats)
    wow = [c for c in cats if "warcraft" in c.name.lower()]
    assert wow, "не найдена категория WoW"
    assert any(c.id == 34 for c in cats)
    assert all(c.url.startswith("https://funpay.com/chips/") for c in cats)


def test_parse_chips_page_reads_title_servers_and_offers():
    html = (FIX / "funpay_chips_34.html").read_text(encoding="utf-8")
    page = funpay.parse_chips_page(html, 34)
    assert page.chip_id == 34
    assert page.title and "warcraft" in page.title.lower()
    assert page.servers, "серверы из фильтра select не найдены"
    assert all(isinstance(k, int) and v for k, v in page.servers.items())
    assert page.offers, "лоты валюты не найдены"
    o = page.offers[0]
    assert o.id and o.url.startswith("https://funpay.com/chips/offer")
    assert o.server
    assert o.price_rub is not None and o.price_rub >= 0


def test_chips_lots_filters_by_server_offline():
    html = (FIX / "funpay_chips_34.html").read_text(encoding="utf-8")

    class H:
        def get(self, url):
            assert url == "https://funpay.com/chips/34/"
            return html

    page, all_offers = funpay.chips_lots(34, H(), limit=None)
    assert all_offers
    prices = [o.price_rub for o in all_offers if o.price_rub is not None]
    assert prices == sorted(prices), "лоты не отсортированы по цене"
    _, none = funpay.chips_lots(34, H(), server="zzz-no-such-server-xx")
    assert none == []
    # фильтр по реальному серверу из фикстуры
    sample = all_offers[0].server
    if sample:
        _, some = funpay.chips_lots(34, H(), server=sample[:5])
        assert some and all(sample[:5].lower() in (o.server or "").lower() for o in some)


def test_num_or_none_parses_russian_numbers():
    assert funpay._num_or_none("1 700 к") == 1700.0
    assert funpay._num_or_none("0,0108 ₽") == 0.0108
    assert funpay._num_or_none("2 отзыва", integer=True) == 2
    assert funpay._num_or_none(None) is None
    assert funpay._num_or_none("нет цифр") is None
