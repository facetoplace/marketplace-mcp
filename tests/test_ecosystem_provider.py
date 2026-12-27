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
        assert provider.search("funpay", "game", 1) == {"platform": "funpay", "status": "unavailable"}
