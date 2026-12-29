import asyncio
import json
from concurrent.futures import Future
from threading import BoundedSemaphore
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from pydantic import ValidationError

from marketplace_mcp import ecosystem_provider as gateway, external, regions, server
from marketplace_mcp.providers import ru, world


def test_regional_tools_and_consistent_discovery():
    names = {tool.name for tool in asyncio.run(server.mcp.list_tools())}
    assert {"list_regions", "list_platforms", "search_region", "search_marketplace"} <= names
    rows = regions.list_platforms()["platforms"]
    assert len({(row["country"], row["id"]) for row in rows}) == len(rows)
    assert set(regions.PLATFORMS) == {row["id"] for row in rows}
    assert set(regions.COUNTRIES) == {row["country"] for row in regions.list_regions()["regions"]}
    for row in rows:
        assert row["country"] in regions.markets_for(row["id"])
    assert server.list_platforms(country="jp", category="convenience")["count"] == 3
    assert server.list_platforms(country="RU", category="pharmacy", include_external=False)["count"] == 0
    assert regions.search_region("ZZ", "retail", "kettle")["status"] == "no_sources"


def test_regional_pages_isolate_failures_and_never_fan_out_to_disabled_stores():
    def run(row, *args):
        if row["id"] == "seven_eleven":
            raise RuntimeError("private")
        return {"platform": row["id"], "status": "ok", "offers": []}

    with patch.object(regions, "_one", side_effect=run) as worker, patch.object(external, "load_servers", return_value=[]):
        page = regions.search_region("JP", "convenience", "鮭", jp_category="onigiri")
        assert page["status"] == "partial" and page["results"][0]["status"] == "unavailable"
        assert worker.call_count == 3 and "private" not in str(page)
        empty = regions.search_region("RU", "home", "paint")
        assert empty["status"] == "not_configured" and "petrovich" in empty["not_configured"]
        assert worker.call_count == 3
        first = regions.search_region("US", "retail", "shoe")
        assert first["next_offset"] == 3 and len(first["results"]) == 3
        last = regions.search_region("US", "retail", "shoe", offset=first["next_offset"])
        assert not {row["platform"] for row in first["results"]}.intersection(row["platform"] for row in last["results"])


def test_timed_out_work_holds_capacity_until_finished():
    slow = Future()
    slow.set_running_or_notify_cancel()
    fast = Future()
    fast.set_result({"platform": "familymart", "status": "ok", "offers": [{"price": 150}]})
    failed = Future()
    failed.set_exception(RuntimeError("private"))
    recovered = Future()
    recovered.set_result({"platform": "seven_eleven", "status": "ok", "offers": []})
    with patch.object(regions, "_slots", BoundedSemaphore(2)), patch.object(regions, "PAGE_TIMEOUT", 0), patch.object(
        regions._pool, "submit", side_effect=[slow, fast, failed, recovered]
    ) as submit:
        page = regions.search_region("JP", "convenience", "onigiri")
        assert page["status"] == "partial" and "private" not in str(page)
        assert [item["status"] for item in page["results"]] == ["timeout", "ok", "unavailable"]
        assert page["results"][1]["offers"][0]["price"] == 150
        assert regions._slots.acquire(blocking=False)
        busy = regions.search_region("JP", "convenience", "onigiri")
        assert all(item["status"] == "busy" for item in busy["results"]) and submit.call_count == 3
        slow.set_result({})
        assert regions._submit().result() == recovered.result()


def test_all_additional_ru_contracts_and_special_inputs():
    for stores in ru.ADDITIONAL.values():
        for store in stores:
            binding = external.find_server(store, external.DEFAULT_CONFIG)
            assert binding and not binding.enabled
            binding.enabled = True
            query = {"cian": "rent:1", "detmir": "pups"}.get(store, "kettle")
            args = {"cian": {"deal": "rent", "region": "1"}, "detmir": {"alias": "pups"}}.get(store, {"query": query})
            schema = {"properties": {name: {"type": "string"} for name in args}}
            name = "detmir_category" if store == "detmir" else store + "_search"
            tools = [{"name": name, "inputSchema": schema}]
            payload = {"data": {"items": [{"title": "Test", "price_rub": 95}]}}
            with patch.object(external, "list_tools", return_value=tools), patch.object(external, "call_tool", return_value=payload) as call:
                result = external.search_external(binding, query, 1, timeout=3)
                call.assert_called_once_with(binding, name, args, timeout=3)
                assert result["offers"][0]["rankable"] == (store != "cian")
    for store, value in [("cian", "buy"), ("detmir", "../private")]:
        assert gateway.search(store, value, 2)["status"] == "invalid_input"


def test_country_and_endpoint_restrictions():
    for params in ({"country": "RU", "platform": "amazon"}, {"country": "DE", "ebay_site": "US", "platform": "ebay"},
                   {"platform": "local_etsy"}, {"platform": "jd", "command": "custom"}):
        try:
            gateway.Search(query="tea", **params)
        except ValidationError:
            continue
        raise AssertionError(params)
    with patch.object(world, "enabled", return_value=False):
        assert world.search("amazon", None, "tea", 1)["status"] == "country_required"
        for key, sites in world.SITES.items():
            for country, site in sites.items():
                query = "tea &next=https://example.org/"
                response = world.search(key, country, query, 1)
                start = response["browser_session_start"]
                url = urlsplit(start["url"])
                assert url.scheme == "https" and url.hostname == urlsplit(site["url"]).hostname
                if not response["manual_search"]:
                    assert list(parse_qs(url.query).values()) == [[query]]
                assert response["currency"] == site["currency"] and start["runtime"] == "desktop"


def test_international_mcp_response_mapping_and_private_isolation():
    product = {"title": "Kettle", "price": {"selling_price": 489, "currency": "INR"}, "url": "https://example.org/kettle"}
    data = {"result": json.dumps({"products": [product]})}
    with patch.object(world, "enabled", return_value=True), patch.object(external, "call_tool", return_value={"data": data}) as call:
        row = gateway.search("flipkart", "kettle", 1, country="IN")["offers"][0]
        assert (row["price"], row["currency"], row["rankable"]) == (489, "INR", False)
        assert call.call_args.args[1:] == ("search_products", {"query": "kettle"})
    with patch.object(world, "local_binding") as binding:
        binding.return_value = external.ExternalServer(id="local_etsy", command="private")
        with patch.object(external, "call_tool", return_value={"data": {"results": []}}) as call:
            assert gateway.search("etsy", "kettle", 1)["status"] == "desktop_required"
            binding.assert_not_called()
            assert world.search("etsy", "US", "kettle", 1, local=True)["status"] == "ok"
            assert call.call_args.args[1] == "search_listings"
    assert world._offers({"data": {"unexpected": []}}, "USD", 1)["status"] == "parser_drift"
    assert world._offers({"data": {"items": [{"title": "Tea", "price_toman": 100}]}}, "TOMAN", 1)["offers"][0]["price"] == 100


def test_private_tools_are_explicit_and_read_only():
    for (key, code), (provider, tool) in world.LOCAL.items():
        binding = external.ExternalServer(id="local_" + provider, command="private", enabled=True)
        query = {"keepa": "B000000001", "facebook_marketplace": "Boston, MA:tea"}.get(key, "tea")
        data = {"history": [100], "private": True} if key == "keepa" else {"items": [{"title": "Tea"}]}
        with patch.object(external, "load_servers", return_value=[binding]), patch.object(external, "call_tool", return_value={"data": data}) as call:
            result = world.search(key, code, query, 2, local=True)
            assert result["status"] == ("history" if key == "keepa" else "ok") and "private" not in str(result)
            assert call.call_args.args[1] == tool
            assert not any(row["id"] == binding.id for row in server.list_platforms()["platforms"])
            row = next(item for item in regions.list_platforms(code, local=True)["platforms"] if item["id"] == key)
            assert regions._one(row, query, 2, None, True)["status"] == "explicit_search_required"
            assert call.call_count == 1


def test_india_prices_and_disabled_modules():
    rows = [{"title": "Kettle", "selling_price": 479}, {"title": "Tea", "price": {"selling_price": 799, "currency": "INR"}}]
    result = world._offers({"data": {"result": json.dumps({"products": rows})}}, "INR", 2)
    assert [(item["price"], item["currency"]) for item in result["offers"]] == [(479, "INR"), (799, "INR")]
    with patch.object(world, "enabled", return_value=True):
        assert all(row["mode"] == "desktop" for row in regions.list_platforms("IN", include_external=False)["platforms"])


def test_hosted_search_pins_tool_and_market_without_leaking_tokens():
    for key, code, tool, field, value in [("idealo", "AT", "search_products", "country", "AT"),
                                           ("amazon", "GB", "search", "marketplace", "amazon-uk"),
                                           ("walmart", "US", "search", "marketplace", "walmart"),
                                           ("digikala", "IR", "search_digikala", "query", "tea")]:
        with patch.object(world, "enabled", return_value=True), patch.object(external, "call_tool", return_value={"is_error": True, "data": "private"}) as call:
            result = world.search(key, code, "tea", 1)
            assert result["status"] == "unavailable" and "private" not in str(result)
            assert call.call_args.args[1] == tool and call.call_args.args[2][field] == value
