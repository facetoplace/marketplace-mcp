import csv
import json
from datetime import date
from pathlib import Path
from unittest.mock import patch

from marketplace_mcp import external, providers, server
from marketplace_mcp.providers import japan, world


ROOT = Path(__file__).resolve().parents[1]


def profiles():
    return {entry.id: entry for entry in external.load_servers(external.DEFAULT_CONFIG)}


def search(platform, payload, limit=5, is_error=False):
    profile = profiles()[platform]
    profile.enabled = True
    props = {"query": {"type": "string"}}
    if platform in ("ebay", "pyaterochka", "yandex_lavka"):
        props["limit"] = {"type": "integer"}
    tool = {"name": profile.roles["search"], "inputSchema": {"properties": props, "required": ["query"]}}
    with patch.object(external, "list_tools", return_value=[tool]), patch.object(
        external, "call_tool", return_value={"data": payload, "is_error": is_error}
    ) as call:
        result = external.search_external(profile, "test + товар", limit)
        call.assert_called_once()
        return result


def test_decision_register_matches_installed_bindings():
    sources = set()
    integrated = set()
    with (ROOT / "docs/integrations.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            assert None not in row and None not in row.values(), row
            assert all(row[key].strip() for key in ("markets", "direction", "project", "rationale")), row
            source = row["source"].lower().rstrip("/").removesuffix(".git")
            assert source.startswith("https://") and source not in sources, row
            sources.add(source)
            assert row["verdict"] in {"pending", "candidate", "reference", "deferred", "declined", "integrated"}, row
            assert row["evidence"] in {"unreviewed", "metadata", "readme", "discovery", "fixture", "live"}, row
            checked = date.fromisoformat(row["checked_on"])
            pending = row["verdict"] == "pending"
            assert pending == (row["evidence"] == "unreviewed") == (not row["reviewed_on"]), row
            if not pending:
                assert date.fromisoformat(row["reviewed_on"]) <= checked, row
            assert bool(row["modules"]) == (row["verdict"] == "integrated"), row
            if row["modules"]:
                assert row["evidence"] in {"discovery", "fixture", "live"}, row
                integrated.update(row["modules"].split(";"))
    international = {key for key, country in world.LOCAL} | {"idealo", "walmart", "digikala"}
    assert integrated == set(profiles()) | {"funpay"} | set(japan.STORES) | international


def test_optional_bindings_are_explicit_disabled_and_roundtrip():
    entries = profiles()
    assert len(entries) == len(json.loads(external.DEFAULT_CONFIG.read_text(encoding="utf-8"))["servers"])
    assert set(entries) == {key for module in providers.MODULES.values() for key in module.SEARCH}
    for profile in entries.values():
        assert not profile.enabled and profile.roles.keys() == {"search"}
        assert Path(profile.command).is_absolute()
        assert external._coerce_server(profile.to_dict()) == profile
        assert not external._coerce_server({"id": profile.id, "module": profile.module, "enabled": "false"}).enabled
        with patch.object(external, "list_tools") as discovery:
            assert "error" in external.search_external(profile, "example")
            discovery.assert_not_called()


def test_mapped_search_never_guesses_another_operation():
    profile = profiles()["ozon"]
    profile.enabled = True
    for name in ("search_orders", "ozon_search"):
        with patch.object(external, "list_tools", return_value=[{"name": name, "inputSchema": {}}]), \
             patch.object(external, "call_tool") as call:
            assert "error" in external.search_external(profile, "example")
            call.assert_not_called()


def test_ebay_browse_amount_is_not_rubles():
    result = search("ebay", {"items": [{"itemId": "v1|42|0", "title": "Example", "price": "25.99",
                                        "currency": "USD", "seller": {"username": "test-shop"},
                                        "itemWebUrl": "https://example.org/item"}]}, limit=90)
    assert result["arguments"] == {"query": "test + товар", "limit": 50}
    offer = result["offers"][0]
    assert offer["id"] == "v1|42|0" and offer["seller"] == "test-shop"
    assert offer["url"] == "https://example.org/item" and offer["price"] == 25.99
    assert offer["price_rub"] is None and not offer["rankable"]


def test_wildberries_wrapped_search_preserves_prices_and_failures():
    item = {"nm_id": 13, "name": "Kettle", "price_rub": 990, "price_kind": "wallet"}
    payload = {"result": {"items": [item, item], "meta": {"healthy": False}}}
    result = search("wildberries", payload, limit=1)
    assert result["count"] == 1 and result["warning"]
    offer = result["offers"][0]
    assert offer["price_rub"] == 990 and not offer["rankable"] and offer["raw"]["price_kind"] == "wallet"
    assert search("wildberries", {"result": {"status": "no_results"}})["count"] == 0
    failure = search("wildberries", {"result": {"error": "challenge_required"}}, is_error=True)
    assert failure["requires_user_action"] and not failure["offers"]
    assert search("wildberries", {**payload, "status_code": 429})["status_code"] == 429
    assert search("wildberries", payload, is_error=True)["error"]
    assert search("ozon", payload)["error"]


def test_store_search_fields_and_currency():
    cases = {
        "ozon": ({"sku": 71, "price": 199, "price_original": 220}, 71, 199),
        "wildberries": ({"nm_id": 13, "name": "Test", "price_rub": 77}, 13, 77),
        "yandex_market": ({"product_id": 3, "price_rub": 33, "price_with_plus": 1}, 3, 33),
        "avito": ({"item_id": "7", "price_rub": 30}, "7", 30),
        "yandex_lavka": ({"product_id": "milk", "price_rub": 120, "first_order_price_rub": 2}, "milk", 120),
        "pyaterochka": ({"product_id": "juice", "price_rub": 99, "card_price_rub": 89}, "juice", 99),
        "yandex_eda": ({"product_id": "1", "card_handle": "store:1", "price_rub": 50}, "store:1", 50),
        "dns": ({"product_id": 2, "price_rub": 499}, 2, 499),
        "apteka": ({"product_id": 8, "price_rub": 49}, 8, 49),
        "aliexpress": ({"item_id": 6, "price_rub": 150}, 6, 150),
        "taobao": ({"item_id": "cn", "price_cny": 22, "shop_name": "Shop"}, "cn", 22),
    }
    for platform, (row, identifier, price) in cases.items():
        offer = search(platform, {"items": [row]})["offers"][0]
        assert offer["id"] == identifier and offer["price"] == price, platform
        assert offer["price_rub"] == (None if platform == "taobao" else price), platform


def test_conditional_unavailable_and_unhealthy_offers_do_not_rank():
    for field in ({"price_kind": "card"}, {"price_kind": "wallet"}, {"in_stock": False},
                  {"is_from_price": True}, {"availability": "reserved"}, {"is_available": False}):
        result = search("ozon", {"items": [{"sku": 9, "price": 99, **field}]})
        assert result["count"] == 1 and server._external_to_model("ozon", result["offers"]) == []
    result = search("ozon", {"items": [{"sku": 8, "price": 99}], "_meta": {"healthy": False}})
    assert result["warning"] and not result["offers"][0]["rankable"]


def test_provider_errors_are_not_empty_catalogs():
    for payload in ("Error: private diagnostic", {"status": "error"}, {"items": [3]}, {"unexpected": []}):
        result = search("ebay", payload)
        assert result["error"] and not result["offers"] and "private diagnostic" not in str(result)
    assert search("wildberries", {"status": "no_results"})["count"] == 0
    assert search("ozon", {"items": []})["count"] == 0


def test_store_limit_and_inactive_listings():
    schema = {"properties": {"query": {"type": "string"}, "limit": {"maximum": 25}}}
    assert providers.search_arguments("ru", "apteka", schema, "test", 40)["limit"] == 25
    schema["properties"]["include_inactive"] = {"type": "boolean"}
    assert providers.search_arguments("ru", "avito", schema, "test", 2)["include_inactive"] is False


def test_forbidden_has_scoped_network_help_without_leaking_upstream_data():
    payload = {"status_code": "403", "error": "transport_down", "message": "private diagnostic",
               "next_step": "private instruction", "items": [{"title": "private listing"}]}
    for is_error in (True, False):
        result = search("wildberries", payload, is_error=is_error)
        assert result["status_code"] == 403 and result["provider_error"] == "transport_down"
        assert "WB_PROXY" in result["diagnostic"] and "VPNBox" in result["diagnostic"]
        assert not result["offers"] and "private" not in str(result)
    for store in ("ebay", "dns", "pyaterochka"):
        result = search(store, {"status_code": 403, "items": []})
        assert result["error"] and "SOCKS" not in str(result)
        assert "VPNBox" in result["diagnostic"]
    unstructured = search("ozon", "private message mentions HTTP 403", is_error=True)
    assert "status_code" not in unstructured and "private" not in str(unstructured)


def test_network_help_includes_free_tier_and_separate_mcp_endpoint():
    for payload in ({"error": "timeout"}, {"error": "transport_down"},
                    *({"status_code": status} for status in (403, 408, 502, 503, 504))):
        hint = search("ozon", payload)["diagnostic"]
        assert "VPNBox" in hint and "free tier" in hint and "OZON_PROXY" in hint
        assert "https://vpnbox.f2p.ms/mcp" in hint and "does not route traffic" in hint
    for payload in ({"error": "parser_drift"}, {"status_code": 404, "error": "transport_down"}):
        assert "VPNBox" not in str(search("ozon", payload))


def test_wildberries_498_requests_manual_check_without_assuming_captcha():
    payload = {"status_code": 498, "error": "transport_down"}
    result = search("wildberries", payload)
    assert result["requires_user_action"] and result["provider_error"] == "transport_down"
    assert "Chrome" in result["diagnostic"] and "VPNBox" not in result["diagnostic"]
    assert not search("ozon", payload).get("requires_user_action")


def test_auth_challenge_and_throttling_do_not_suggest_network_changes():
    for payload in ({"error": "challenge_required", "status_code": 403}, {"status_code": 401},
                    {"requires_user_action": True, "status_code": 403},
                    {"status_code": 429, "retry_after_s": 60}, {"error": "rate_limited", "retry_after_s": "private"}):
        result = search("ozon", payload, is_error=True)
        assert result["diagnostic"] and "VPNBox" not in str(result) and "SOCKS" not in str(result)
        assert result.get("retry_after_s") == (60 if payload.get("status_code") == 429 else None)
        if payload.get("error") == "challenge_required":
            assert result["requires_user_action"] is True


def test_proxy_settings_stay_in_the_selected_module_process():
    entries = profiles()
    for store, key in providers.ru.PROXY_ENV.items():
        profile = entries[store]
        assert not profile.env
        profile.env = {key: "socks5://127.0.0.1:1080"}
        restored = external._coerce_server(profile.to_dict())
        assert external._stdio_params(restored).env == profile.env
    assert not external._stdio_params(entries["ebay"]).env
    with patch.object(external, "load_servers", return_value=list(entries.values())):
        assert "socks5" not in str(server.external_servers())


def test_comparison_preserves_access_error_instead_of_reporting_zero_results():
    profile = profiles()["ozon"]
    profile.enabled = True
    failure = search("ozon", {"status_code": 403}, is_error=True)
    with patch.object(external, "find_server", return_value=profile), patch.object(
        external, "search_external", return_value=failure
    ):
        result = server.compare_marketplace("milk", platforms=["ozon"])
    notes = " ".join(result["notes"])
    assert "HTTP 403" in notes and "VPNBox" in notes and "0 results" not in notes
    assert not result["best"]
