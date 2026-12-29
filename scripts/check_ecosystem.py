"""Exercise the optional gateway registry and signed provider without network access."""

import asyncio
import json
from dataclasses import replace
from pathlib import Path

import httpx
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ecosystem.connector import Connector, registry

from marketplace_mcp.ecosystem_provider import create_app


async def main():
    project = registry().get("marketplace")
    if not project:
        raise SystemExit("Enable marketplace in the test gateway registry (docs/ecosystem.md)")
    if hasattr(project, "contributions"):
        manifest = Path(__file__).resolve().parents[1] / "config/ecosystem-contributions.json"
        assert json.loads(manifest.read_text(encoding="utf-8")) == {"project": project.name, **project.contributions}
    assert not project.writes and project.tools == dict.fromkeys(
        ("search", "list_regions", "list_platforms", "search_region"), "public"
    )
    key = Ed25519PrivateKey.generate()
    app = create_app(public_key=key.public_key())
    connector = Connector(None, key, {"marketplace": project}, {"marketplace": httpx.ASGITransport(app=app)})
    scope = {"headers": [], "actor": None}
    async with app.router.lifespan_context(app):
        tools = await connector.discover(scope, project)
        assert {tool.name for tool in tools} == {"marketplace_search", "marketplace_list_regions",
                                                "marketplace_list_platforms", "marketplace_search_region"}
        regions = await connector.call(scope, "marketplace_list_regions", {})
        assert any(row["country"] == "JP" for row in regions.structuredContent["regions"])
        filters = {"country": "CN", "category": "wholesale"}
        stores = await connector.call(scope, "marketplace_list_platforms", filters)
        assert [row["id"] for row in stores.structuredContent["platforms"]] == ["1688"]
        page = await connector.call(scope, "marketplace_search_region", {**filters, "query": "tea"})
        assert page.structuredContent["results"][0]["status"] == "desktop_required"
        bad = await connector.call(scope, "marketplace_search_region", {**filters, "query": "tea", "limit": 11})
        assert bad.isError
        arguments = {"query": "kettle", "platform": "avito"}
        result = await connector.call(scope, "marketplace_search", arguments)
        assert result.structuredContent["status"] == "desktop_required"
        invalid = await connector.call(scope, "marketplace_search", {**arguments, "url": "https://example.org"})
        assert invalid.isError
        previous = replace(project, tools={"search": "public"})
        rollback = Connector(None, key, {"marketplace": previous}, {"marketplace": httpx.ASGITransport(app=app)})
        assert [tool.name for tool in await rollback.discover(scope, previous)] == ["marketplace_search"]
        blocked = await rollback.call(scope, "marketplace_search_region", {**filters, "query": "tea"})
        assert blocked.isError
        handoff = await rollback.call(scope, "marketplace_search", {"platform": "taobao", "query": "tea"})
        assert handoff.structuredContent["currency"] == "CNY" and handoff.structuredContent["requires_user_action"]
    print("Marketplace discovery, signed handoff, input validation and single-tool rollback passed")


if __name__ == "__main__":
    asyncio.run(main())
