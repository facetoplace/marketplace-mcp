from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from pydantic import ValidationError

from marketplace_mcp import ecosystem_provider as provider


def test_desktop_handoff_is_not_a_cloud_browser_or_empty_result():
    query = "kettle &next=https://example.org/#ref"
    with patch.object(provider.server, "search_marketplace") as cloud, patch.object(provider.external, "find_server") as config:
        for platform in ("wildberries", "ozon", "avito"):
            result = provider.search(platform, query, 3)
            assert result["requires_user_action"] and "offers" not in result
            start = result["browser_session_start"]
            assert start["runtime"] == "desktop" and start["profile_id"] == "marketplace-" + platform
            url = urlsplit(start["url"])
            assert url.hostname == f"www.{platform}.ru" and list(parse_qs(url.query).values()) == [[query]]
        cloud.assert_not_called()
        config.assert_not_called()


def test_ecosystem_search_rejects_untrusted_controls():
    for override in ({"platform": "external_call"}, {"url": "http://localhost"}, {"limit": 11},
                     {"limit": True}, {"query": "   "}, {"command": "test"}, {"profile_id": "other"}):
        try:
            provider.Search.model_validate({"platform": "plati", "query": "game", **override})
        except ValidationError:
            continue
        raise AssertionError(override)


def test_ecosystem_search_limits_fields_and_preserves_failures():
    row = {"name": "Game", "price_rub": 30, "raw": "private", "url": "https://example.org"}
    with patch.object(provider.server, "search_marketplace", return_value={"results": [{"offers": [row, row]}]}):
        result = provider.search("plati", "game", 1)
        assert result["count"] == 1 and result["offers"][0]["title"] == "Game" and "private" not in str(result)
    with patch.object(provider.external, "find_server", return_value=None):
        assert provider.search("yandex_market", "game", 1)["status"] == "not_configured"
    with patch.object(provider.server, "search_marketplace", return_value={"results": [{"error": "private"}]}):
        failure = provider.search("funpay", "game", 1)
        assert failure["status"] == "unavailable" and "private" not in str(failure)


def test_all_shipped_markets_have_a_search_route():
    from marketplace_mcp import registry

    catalog = registry.all_platforms(config_path=provider.external.DEFAULT_CONFIG)
    assert set(provider.Search.model_json_schema()["properties"]["platform"]["enum"]) == {row["id"] for row in catalog}
    with patch.object(provider.external, "find_server", return_value=None):
        for row in catalog:
            platform = row["id"]
            if platform not in provider.STOREFRONTS:
                continue
            query = "茶叶" if platform == "taobao" else "tea & milk"
            result = provider.search(**provider.Search(platform=platform, query=query).model_dump())
            assert result["region"] == row["region"] and result["currency"] == row["currency"]
            url = urlsplit(result["browser_session_start"]["url"])
            assert url.scheme == "https" and list(parse_qs(url.query).values()) == [[query]]


def test_authorized_ebay_preserves_usd_and_lavka_uses_ru_module():
    for platform, module, currency in [("ebay", "ebay", "USD"), ("yandex_lavka", "ru", "RUB")]:
        binding = provider.external.ExternalServer(id=platform, module=module, enabled=True)
        row = {"price": 12, "currency": currency}
        with patch.object(provider.external, "find_server", return_value=binding), patch.object(
            provider.external, "search_external", return_value={"offers": [row]}
        ) as search:
            result = provider.search(platform, "tea", 1)
            search.assert_called_once_with(binding, "tea", 1, timeout=10)
            offer = result["offers"][0]
            assert offer["currency"] == currency and offer["price"] == 12
            assert offer["price_rub"] is None and not offer["rankable"]
