# Hall of Fame

[Selection criteria](selection.md) · [All decisions](integrations.csv) · [Nominate a practice](../.github/ISSUE_TEMPLATE/integration.md)

These are examples to learn from, not a ranking or a list of approved installations. Each entry recognizes **one practice** at a linked revision. The registry owns the current verdict; the evidence below describes what we checked for this edition on **2026-12-27**.

## Comparing prices without misleading the buyer

**[Vladimir-Human/ru-marketplace-mcp](https://github.com/Vladimir-Human/ru-marketplace-mcp/tree/c1aabaded143fc0eb7c739d53b9b1f4cab0fa56d)** · `integrated` · release 3.1.2

Its comparison examples separate wallet or card discounts from ordinary prices. A lower number does not automatically make an offer the best match. Our [bridge](../src/marketplace_mcp/external.py) keeps offers visible while excluding flagged conditional, starting or degraded prices from ranking.

**Try this:** give a fixture a cheaper wallet-only offer and a regular offer. Only the latter should compete in the ordinary-price ranking. We selected individual search tools, not the upstream ranking engine. [Live checks](modules.md#verification-record) covered only some markets and did not validate every pricing rule.

## Giving a buyer one narrow operation

**[cunicopia-dev/ebay-mcp](https://github.com/cunicopia-dev/ebay-mcp/tree/e2a455626c2e149b9e21b588e193a35860a4e9d4)** · `integrated` · stdio fixture

The eBay Browse wrapper separates listing search, item details and price summaries. Our [eBay binding](../src/marketplace_mcp/providers/ebay.py) selects only `ebay_search`. A buyer does not need a generic API caller to find a listing.

**Try this:** remove `ebay_search` from a test tool list. The binding should report the missing operation, not guess another tool. A synthetic search passed; live eBay access still requires an authorized application.

## Separating API discovery from execution

**[eBay/npm-public-api-mcp](https://github.com/eBay/npm-public-api-mcp/tree/4baa7051a5f98c8c8a310d681f4cbec269387157)** · `reference` · README review

The official project's `query_ebay_api` discovers REST operations; `call_ebay_api` invokes them. That distinction helps a maintainer inspect an API without making arbitrary execution part of the shopper's interface.

**Try this:** identify the required operation and input fields in the specification before writing a binding. We use this project for design guidance, not as the runtime behind our eBay search. The two eBay entries answer different questions.

## Keeping a product tied to its market

**[idealo/mcp-server-guide](https://github.com/idealo/mcp-server-guide/tree/8c710505a3d913d9b528de291eb4827e3cca0783)** · `candidate` · README review

The guide passes a short-lived `productRef` from `search_products` to details, offers and history. The reference belongs to a market. Reusing a product name alone could silently select another variant or storefront.

**Try this:** specify how the adapter handles an expired German reference or a switch to the UK. Require a new search instead of silently reusing the handle. The hosted service's limits and live behavior remain unverified here.

## Reusing a parser without adopting account automation

**[funpayhub/funpayparsers](https://github.com/funpayhub/funpayparsers/tree/fda082b7b71c2b258fab1c4e6c34a6e358b152e8)** · `integrated` · parser 0.11.0, fixtures and live search

`OfferPreviewsParser` accepts page content. Our [FunPay adapter](../src/marketplace_mcp/funpay.py) can test parsing separately from fetching, deduplicate offer IDs and map currency without adding an account bot.

**Try this:** parse a synthetic category with a duplicate ID and an unknown currency. Keep one listing per ID and leave the unknown RUB price unset. The dependency does not grant permission to redistribute upstream code.

## Nominate or revisit an example

Use the [source issue template](../.github/ISSUE_TEMPLATE/integration.md). Link the registry row or propose a new one. Include a dated revision, the exact practice, a reproducible check and one limit. Describe what another adapter could learn, even if we should never install the project.

Maintainers verify the example against the linked source. Documentation is enough for a documented design; runtime claims need a fixture or a scoped live result. Metadata, stars and a successful installation alone are not enough. Update or remove an example if its evidence no longer supports the lesson; preserve the decision history in the registry and Git.
