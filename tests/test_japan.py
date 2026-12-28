from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import httpx
from pydantic import ValidationError

from marketplace_mcp import ecosystem_provider as provider, server
from marketplace_mcp.providers import ebay, japan


def test_japanese_category_cards_and_tax_inclusive_prices():
    fixtures = {
        "seven_eleven": ('<div class="list_inner"><div class="detail"><div class="item_ttl"><a href="/item">鮭</a></div>'
                         '<div class="item_price">150円（税込162.00円）</div><div class="item_region">関東</div></div></div>'),
        "familymart": ('<div class="ly-mod-infoset3"><a href="/item"><p class="ly-mod-infoset3-name">鮭</p>'
                       '<p class="ly-mod-infoset3-price">150円 （税込162円）</p></a><p class="ly-mod-infoset3-notes">関東</p></div>'),
        "lawson": ('<div class="productList"><a href="/item"><p class="ttl">鮭</p>'
                   '<p class="price"><span>162</span>円(税込)</p><div class="smalltxt">関東</div></a></div>'),
    }
    for platform, html in fixtures.items():
        page = japan.STORES[platform][1].format("rice")
        assert not japan.parse(platform, page, html.replace('/item', 'https://other.example/item'))
        response = httpx.Response(200, text=html, request=httpx.Request("GET", page))
        with patch.dict(japan._cache, clear=True), patch.object(httpx, "get", return_value=response) as fetch:
            result = server.search_marketplace("鮭", [platform], jp_category="onigiri")["results"][0]
            offer = result["offers"][0]
            assert offer["price"] == 162 and offer["currency"] == "JPY" and offer["tax_included"]
            assert offer["notes"] == ["関東"] and offer["stock"] is None and not offer["rankable"]
            assert provider.search(platform, "онигири", 1)["offers"] == [offer]
            assert provider.search(platform, "梅", 1, jp_category="onigiri")["count"] == 0
            fetch.assert_called_once()


def test_missing_category_and_unrecognized_catalog_are_not_empty_results():
    with patch.object(japan, "_load", return_value=[]) as load:
        assert provider.search("lawson", "鮭", 1)["status"] == "category_required"
        load.assert_not_called()
        assert provider.search("lawson", "onigiri", 1)["status"] == "parser_drift"
    for args in [dict(platform="lawson", jp_category="../products"), dict(platform="ebay", ebay_site="evil.example"),
                 dict(platform="rakuten", ebay_site="US"), dict(platform="avito", jp_category="sushi")]:
        try:
            provider.Search(query="tea", **args)
        except ValidationError:
            continue
        raise AssertionError(args)


def test_rakuten_and_international_ebay_handoffs():
    query = "茶 &next=/"
    result = provider.search(**provider.Search(platform="rakuten", query=query).model_dump())
    url = urlsplit(result["browser_session_start"]["url"])
    assert url.hostname == "search.rakuten.co.jp" and parse_qs(url.query) == {"sitem": [query]}
    assert result["region"] == "JP" and result["currency"] == "JPY"
    with patch.object(provider.external, "find_server", return_value=None) as config:
        for site, (host, currency) in ebay.SITES.items():
            result = provider.search("ebay", query, 2, ebay_site=site)
            url = urlsplit(result["browser_session_start"]["url"])
            assert url.hostname == host and parse_qs(url.query) == {"_nkw": [query]}
            assert result["region"] == site and result["currency"] == currency
        config.assert_called_once_with("ebay")
