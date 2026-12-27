# Architecture

The local client starts the [stdio server](../src/marketplace_mcp/server.py). `list_platforms` and `platform_info` read the [registry](../src/marketplace_mcp/registry.py) without starting providers.

## Search

1. `search_marketplace` validates the query and selects platform IDs. Without an explicit selection it searches `plati` and `funpay` only.
2. Built-in dispatch calls [Plati](../src/marketplace_mcp/plati.py) or [FunPay](../src/marketplace_mcp/funpay.py). Their results retain platform-specific fields. Category and detail tools for these sites are not generic external calls.
3. Other IDs resolve through the [external bridge](../src/marketplace_mcp/external.py). It reads local configuration, lists the enabled provider's tools, selects a search role and maps its response to offers. Downstream HTTP support does not expose this server over HTTP.
4. Inspect each result's `error` and `offers`. An empty set, a disabled provider and a failed request are different outcomes.

## Comparison

`compare_marketplace` maps results into the [ranking model](../src/marketplace_mcp/compare.py). Only positive ruble prices are ranked. An external offer needs an explicit ruble price or an amount identified as RUB by its data or provider configuration. There is no currency conversion.

The [optional profiles](modules.md) keep non-RUB prices, flagged card or wallet prices, starting prices, reserved listings and explicitly unavailable offers visible in search but out of ranking. A provider health warning also excludes its results. A missing stock flag does not establish availability.

Ranking uses relative price (70%) and seller trust (30%). It does not establish that offers are interchangeable. Check duration, edition, region and final variant price before recommending a listing. The [term parser](../src/marketplace_mcp/terms.py) and platform-specific tools help with subscription periods.

## Extension boundary

Today the native paths are explicitly wired in the server. Adding a registry entry alone does not implement search. Use [external configuration](external-mcp.md) for an existing MCP or [contribute a native adapter](../CONTRIBUTING.md) when custom parsing is required.
