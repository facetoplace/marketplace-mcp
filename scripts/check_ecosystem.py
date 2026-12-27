"""Exercise the optional gateway registry and signed provider without network access."""

import asyncio

import httpx
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ecosystem.connector import Connector, registry

from marketplace_mcp.ecosystem_provider import create_app


async def main():
    project = registry().get("marketplace")
    if not project:
        raise SystemExit("Enable marketplace in the test gateway registry (docs/ecosystem.md)")
    key = Ed25519PrivateKey.generate()
    app = create_app(public_key=key.public_key())
    connector = Connector(None, key, {"marketplace": project}, {"marketplace": httpx.ASGITransport(app=app)})
    scope = {"headers": [], "actor": None}
    async with app.router.lifespan_context(app):
        tools = await connector.discover(scope, project)
        assert [tool.name for tool in tools] == ["marketplace_search"]
        arguments = {"query": "kettle", "platform": "avito"}
        result = await connector.call(scope, "marketplace_search", arguments)
        assert result.structuredContent["status"] == "desktop_required"
        invalid = await connector.call(scope, "marketplace_search", {**arguments, "url": "https://example.org"})
        assert invalid.isError
    print("Marketplace discovery, signed handoff and input validation passed")


if __name__ == "__main__":
    asyncio.run(main())
