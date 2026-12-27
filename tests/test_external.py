"""Офлайн-тесты моста к внешним MCP (external.py) и реестра (registry.py).

Живые тесты поднимают tests/stub_mcp_server.py как отдельный stdio-процесс и
проверяют: список инструментов, вызов, автоподбор роли search и нормализацию.
"""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
from unittest.mock import patch

from marketplace_mcp import external, registry

ROOT = pathlib.Path(__file__).resolve().parent.parent
STUB = ROOT / "tests" / "stub_mcp_server.py"


def _stub_server() -> external.ExternalServer:
    return external.ExternalServer(id="stub", title="Stub", platform="stub",
                                   transport="stdio",
                                   command=sys.executable, args=[str(STUB)])


def test_to_price_variants():
    assert external._to_price(199) == 199.0
    assert external._to_price("1 299,90 ₽") == 1299.90
    assert external._to_price({"value": 42}) == 42.0
    assert external._to_price(None) is None


def test_normalize_offers_shapes():
    data = {"products": [
        {"id": "A1", "name": "Товар A", "price_rub": 199.0, "url": "https://x/a1",
         "seller": "S1", "reviews": 12},
        {"id": 7, "title": "Товар B", "price": 350, "link": "https://x/a2", "shop": "S2"},
    ]}
    offers = external.normalize_offers("stub", data, default_currency="RUB")
    assert len(offers) == 2
    assert offers[0]["title"] == "Товар A"
    assert offers[0]["price_rub"] == 199.0
    assert offers[0]["url"] == "https://x/a1"
    assert offers[0]["seller"] == "S1"
    assert offers[0]["volume"] == 12
    assert offers[1]["title"] == "Товар B"
    assert offers[1]["price_rub"] == 350.0
    assert offers[1]["url"] == "https://x/a2"


def test_normalize_offers_flat_list_and_nested():
    assert len(external.normalize_offers("p", [{"id": 1, "name": "a"}])) == 1
    nested = {"result": {"items": [{"id": 2, "title": "b", "price": "10"}]}}
    offers = external.normalize_offers("p", nested)
    assert len(offers) == 1 and offers[0]["price"] == 10.0
    assert offers[0]["price_rub"] is None


def test_external_currency_is_not_a_ruble_conversion():
    rows = [{"price": 10, "currency": "usd"},
            {"price": {"amount": 19, "currency": "CNY"}},
            {"price": 12, "currency": "USD", "price_rub": 950}]
    offers = external.normalize_offers("stub", rows, default_currency="RUB")
    assert [offer["currency"] for offer in offers] == ["USD", "CNY", "USD"]
    assert [offer["price_rub"] for offer in offers] == [None, None, 950]
    assert external.normalize_offers("stub", [{"price": 9}], "USD")[0]["price_rub"] is None
    assert external.normalize_offers("stub", [{"price_rub": 500}], "USD")[0]["currency"] == "RUB"


def test_public_config_has_no_enabled_servers():
    servers = external.load_servers(external.DEFAULT_CONFIG)
    assert servers and not any(server.enabled for server in servers)


def test_disabled_server_cannot_be_probed_or_called():
    from marketplace_mcp import server
    disabled = external.ExternalServer(id="disabled", enabled=False)
    with patch.object(external, "find_server", return_value=disabled), \
         patch.object(external, "list_tools") as listing, patch.object(external, "call_tool") as call:
        assert "enabled=false" in server.external_tools("disabled")["error"]
        assert "enabled=false" in server.external_call("disabled", "example")["error"]
        listing.assert_not_called()
        call.assert_not_called()


def test_guess_params_and_arguments():
    tool = {"name": "search_products",
            "inputSchema": {"type": "object",
                            "properties": {"query": {"type": "string"},
                                           "limit": {"type": "integer"}},
                            "required": ["query"]}}
    assert external._guess_query_param(tool) == "query"
    assert external._guess_limit_param(tool) == "limit"
    assert external.build_search_arguments(tool, "iphone", 5) == {"query": "iphone", "limit": 5}
    kw = {"name": "find_items",
          "inputSchema": {"properties": {"keyword": {"type": "string"},
                                         "page_size": {"type": "integer"}}}}
    assert external.build_search_arguments(kw, "x") == {"keyword": "x"}




def test_search_arguments_template_url_encodes_query():
    tool = {"name": "shop_request", "inputSchema": {"properties": {"path": {"type": "string"}}}}
    assert external.build_search_arguments(
        tool, "телефон iphone",
        templates={"marketplace": "ozon.ru", "path": "/search/?text={query}"}
    ) == {
        "marketplace": "ozon.ru",
        "path": "/search/?text=%D1%82%D0%B5%D0%BB%D0%B5%D1%84%D0%BE%D0%BD%20iphone",
    }


def test_search_arguments_render_nested_templates():
    tool = {"name": "shop_request", "inputSchema": {"properties": {"path": {"type": "string"}}}}
    args = external.build_search_arguments(
        tool, "a/b", templates={"path": "/search/{query}", "meta": ["{query}"]}
    )
    assert args == {"path": "/search/a%2Fb", "meta": ["a%2Fb"]}


def test_search_external_reports_missing_required_role_arguments():
    server = external.ExternalServer(id="ozon", platform="ozon", roles={"search": "shop_request"},
                                     role_args={"search": {"path": "/search/{query}"}})
    tool = {"name": "shop_request", "inputSchema": {"required": ["marketplace", "path"],
             "properties": {"marketplace": {}, "path": {}}}}
    with patch.object(external, "list_tools", return_value=[tool]):
        result = external.search_external(server, "iphone")
    assert result["count"] == 0
    assert "marketplace" in result["error"]
    assert "role_args.search" in result["diagnostic"]


def test_search_external_applies_and_caps_limit():
    server = external.ExternalServer(id="stub", platform="stub", roles={"search": "search_products"})
    tool = {"name": "search_products", "inputSchema": {"properties": {"query": {}, "limit": {}}}}
    data = {"products": [{"id": i, "name": f"item {i}", "price": i} for i in range(4)]}
    with patch.object(external, "list_tools", return_value=[tool]), patch.object(
        external, "call_tool", return_value={"data": data, "is_error": False}
    ):
        result = external.search_external(server, "x", limit=2)
    assert result["requested_limit"] == 2
    assert result["count"] == 2
    assert result["arguments"] == {"query": "x", "limit": 2}


def test_compact_raw_bounds_diagnostics():
    result = external._compact_raw({"x": "a" * 5000})
    assert len(result) <= 4001 and result.endswith("…")



def test_config_roundtrip_preserves_role_args():
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "external_servers.json"
        server = external.ExternalServer(
            id="ozon", platform="ozon", command="npx", roles={"search": "shop_request"},
            role_args={"search": {"path": "/search/?text={query}"}},
        )
        external.register_server(server, cfg)
        loaded = external.load_servers(cfg)[0]
        assert loaded.role_args == {"search": {"path": "/search/?text={query}"}}

def test_config_roundtrip_and_register():
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "external_servers.json"
        assert external.load_servers(cfg) == []
        srv = external.ExternalServer(id="ozon", platform="ozon", command="npx",
                                      args=["-y", "shopper-mcp"], roles={"search": "s"})
        assert external.register_server(srv, cfg)["action"] == "added"
        # повторная регистрация без replace — без изменений
        assert external.register_server(srv, cfg)["reason"] == "already_exists"
        loaded = external.load_servers(cfg)
        assert len(loaded) == 1 and loaded[0].id == "ozon"
        assert loaded[0].roles == {"search": "s"}
        assert external.find_server("OZON", cfg).platform == "ozon"
        # replace обновляет
        srv2 = external.ExternalServer(id="ozon", platform="ozon", enabled=False)
        assert external.register_server(srv2, cfg, replace=True)["action"] == "updated"
        assert external.load_servers(cfg)[0].enabled is False


def test_registry_native_and_platform_info():
    ids = [p["id"] for p in registry.native_platforms()]
    assert "plati" in ids and "funpay" in ids
    info = registry.platform_info("plati")
    assert info["kind"] == "native" and "search" in info["capabilities"]
    assert registry.platform_info("nope") is None
    no_ext = registry.all_platforms(include_external=False)
    assert all(p["kind"] == "native" for p in no_ext)


def test_registry_external_from_config():
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "external_servers.json"
        cfg.write_text(json.dumps({"servers": [
            {"id": "avito", "platform": "avito", "transport": "stdio",
             "command": "npx", "enabled": True, "roles": {"search": "search_listings"}}
        ]}), encoding="utf-8")
        platforms = registry.external_platforms(str(cfg))
        assert platforms[0]["id"] == "avito"
        assert platforms[0]["kind"] == "external_mcp"
        assert "search" in platforms[0]["capabilities"]
        info = registry.platform_info("avito", str(cfg))
        assert info["source"].startswith("external MCP")


# --- Живые тесты через stdio-процесс --------------------------------------

def test_live_list_tools():
    tools = external.list_tools(_stub_server())
    names = {t["name"] for t in tools}
    assert {"search_products", "find_items", "product_details"} <= names


def test_live_call_tool():
    server = _stub_server()
    result = external.call_tool(server, "product_details", {"item_id": "A1"})
    assert result["is_error"] is False
    assert result["data"]["description"] == "Описание A1"


def test_live_search_external_autodetect():
    result = external.search_external(_stub_server(), "тест", limit=2)
    assert result["tool"] == "search_products"
    assert result["count"] == 2
    assert result["offers"][0]["title"] == "Товар A"
    assert result["offers"][0]["price_rub"] == 199.0


def test_live_search_declared_role():
    server = _stub_server()
    server.roles = {"search": "find_items"}
    result = external.search_external(server, "тест")
    # find_items принимает keyword, а не query — аргумент должен совпасть со схемой
    assert result["tool"] == "find_items"
    assert "keyword" in result["arguments"]
    assert result["count"] == 3


def test_live_missing_command_reports_error():
    bad = external.ExternalServer(id="bad", transport="stdio", command="")
    try:
        external.list_tools(bad)
    except external.ExternalMCPError:
        return
    raise AssertionError("ожидалась ExternalMCPError")
