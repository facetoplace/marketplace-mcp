# Marketplace MCP

**English** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

A modular [MCP](https://modelcontextprotocol.io) server for **searching and comparing offers across marketplaces** through a single tool surface.

**plati.market** and **FunPay** are built in. [Optional modules](docs/modules.md) add search bindings for Ozon, eBay and 48 other storefronts. They are disabled by default. Tool discovery is not a guarantee of live coverage.

[Compatibility matrix](docs/integrations.md) · [Open integration registry](docs/integrations.csv) · [Suggest a source](.github/ISSUE_TEMPLATE/integration.md)

[How we select integrations](docs/selection.md) · [Hall of Fame](docs/hall-of-fame.md)

## Why

- **One entry point.** The agent calls the same tools; platform differences stay behind adapters.
- **Buyer-first sources.** Prefer a supported buyer or partner API. Seller inventory alone is not a public catalog.
- **Described for agents.** Every platform exposes machine-readable metadata (access type, auth, limits, capabilities) via `list_platforms` / `platform_info`.
- **Comparison across platforms.** Search and rank offers from several marketplaces in one normalized model.
- **Read-only by default.** No writes, no publishing; respect `robots.txt`, rate limits and licenses. Secrets never live in the repo.

[Documentation](docs/README.md) · [Windows, macOS and Linux setup](docs/quickstart.md) · [Platforms by region](docs/platforms.md) · [Roadmap](docs/roadmap.md) · [Contributing](CONTRIBUTING.md)

## Coverage by country

[Regional catalog](docs/regions.md): 80 platform IDs across 45 markets, including optional modules and browser links.

| Market / stores | Country codes | Search access |
| --- | --- | --- |
| Russia | 🇷🇺 `RU` | Plati and FunPay built in. Modules for Magnit, Yandex Market, pharmacies and more. Regional search returns links for Ozon, Wildberries and Avito. |
| Japan | 🇯🇵 `JP` | Built-in category search at 7-Eleven, FamilyMart and Lawson. Rakuten uses the browser. |
| India · Amazon.in, Flipkart | 🇮🇳 `IN` | Optional module for both stores; live INR prices verified. |
| China | 🇨🇳 `CN` | Local modules for JD and Taobao. Regional links for Taobao, 1688 and Xiaohongshu. |
| Amazon | 🇦🇪 `AE` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇧🇷 `BR` · 🇨🇦 `CA` · 🇩🇪 `DE` · 🇪🇬 `EG` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇪 `IE` · 🇮🇳 `IN` · 🇮🇹 `IT` · 🇯🇵 `JP` · 🇲🇽 `MX` · 🇳🇱 `NL` · 🇵🇱 `PL` · 🇸🇦 `SA` · 🇸🇪 `SE` · 🇸🇬 `SG` · 🇹🇷 `TR` · 🇺🇸 `US` · 🇿🇦 `ZA` | Authorized Logimu access: `AU BR CA DE ES FR GB IT JP MX US`. Browser elsewhere. |
| eBay | 🇦🇹 `AT` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇨🇦 `CA` · 🇨🇭 `CH` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇭🇰 `HK` · 🇮🇪 `IE` · 🇮🇹 `IT` · 🇲🇾 `MY` · 🇳🇱 `NL` · 🇵🇭 `PH` · 🇵🇱 `PL` · 🇸🇬 `SG` · 🇹🇼 `TW` · 🇺🇸 `US` | US API with credentials; browser elsewhere. |
| idealo | 🇦🇹 `AT` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇹 `IT` | Optional service with authorization. |
| Walmart (Logimu) | 🇺🇸 `US` | Optional service with authorization. |
| Etsy, Facebook Marketplace, Depop, Poshmark, Keepa | 🇺🇸 `US` | Private local modules |
| Wallapop, Vinted | 🇪🇸 `ES` | Private local modules |
| AliExpress Canada | 🇨🇦 `CA` | Private local modules |
| Digikala | 🇮🇷 `IR` | Optional module; live search unverified. |
| Mercado Libre / Livre | 🇦🇷 `AR` · 🇧🇷 `BR` · 🇨🇱 `CL` · 🇨🇴 `CO` · 🇪🇨 `EC` · 🇲🇽 `MX` · 🇵🇪 `PE` · 🇺🇾 `UY` | Browser link only. |
| Shopee | 🇧🇷 `BR` · 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇹🇼 `TW` · 🇻🇳 `VN` | Browser link only. |
| Lazada | 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇻🇳 `VN` | Browser link only. |
| Noon | 🇦🇪 `AE` · 🇪🇬 `EG` · 🇸🇦 `SA` | Browser link only. |
| Jumia | 🇪🇬 `EG` · 🇰🇪 `KE` · 🇳🇬 `NG` | Browser link only. |
| Coupang | 🇰🇷 `KR` | Browser link only. |
| Kaspi | 🇰🇿 `KZ` | Browser link only. |
| Trendyol | 🇹🇷 `TR` | Browser link only. |

### Where we’re headed

Add convenience stores in Taiwan and Thailand, expand India beyond Amazon and Flipkart, and test direct search for Coupang, Mercado Libre, Noon and Jumia. In Russia and Japan, improve store-level availability and distinguish regular prices from loyalty discounts.

[Community roadmap](docs/roadmap.md) · [Suggest a connector](.github/ISSUE_TEMPLATE/integration.md)

## Hosted search via FaceToPlace Ecosystem MCP

For read-only search without a local installation, connect your MCP client to `https://facetoplace.app/eco` (Streamable HTTP). Call `marketplace_search` with `{"platform":"taobao","query":"茶叶","limit":3}`. Neron Agent discovers it as `facetoplace_marketplace_search`.

Check the live schema for deployed routes. Some return a search link for a local browser (`desktop_required`), not listings. [Setup and examples](docs/ecosystem.md). For the full local toolset, install the stdio server below.

`list_regions()` → `list_platforms(country="IN", category="electronics")` → `search_region(country="IN", category="electronics", query="kettle")`

## Install

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Run

```bash
PYTHONPATH=src .venv/bin/python -m marketplace_mcp.server
```

The server speaks MCP over **stdio**. Only the MCP protocol goes to stdout; logs go to stderr.

### Calling a single tool without a client

When the server is not connected to a client, use the runner script (it starts the server over stdio and prints the JSON result):

```bash
# list tools
.venv/bin/python scripts/mcp_call.py --list

# arguments as JSON
.venv/bin/python scripts/mcp_call.py funpay_chips_lots '{"chip_id": 34, "server": "havens"}'

# arguments as key=value pairs (numbers/booleans are coerced)
.venv/bin/python scripts/mcp_call.py funpay_gold server=havens limit=20
.venv/bin/python scripts/mcp_call.py search_plati query=diablo max_pages=1

# force a type: key:str=, key:int=, key:float=, key:bool=, key:json=
.venv/bin/python scripts/mcp_call.py funpay_category_lots category_id=1217 contains:str=12
.venv/bin/python scripts/mcp_call.py plati_period_offers query=spotify months:float=12 enrich=15

# a single JSON object (--json flag)
.venv/bin/python scripts/mcp_call.py --json search_plati '{"query":"spotify","months":12}'
```

## Tools

| Tool | What it does |
|---|---|
| `search_plati(query, max_pages=2, months=None, enrich=25, nearest=False)` | Search on plati.market via the public `search.ashx`. Duplicates are removed by `id`. With `months` it returns the price for that term (see "Subscription terms"). |
| `plati_period_offers(query, months=12, max_pages=1, enrich=25, nearest=False)` | plati prices for a specific subscription term (1/3/6/12/24 months), cheapest first. |
| `search_funpay(query, max_categories=3, limit=50, contains=None, months=None, sort="price")` | Searches FunPay sections by game name, then fetches section lots. `months` keeps only lots with that term; `sort` is `price`/`price_desc`. |
| `compare_offers(query, limit=10, max_pages=2, max_categories=3, months=None, exclude_noise=True)` | Ranks offers from both platforms. `exclude_noise` filters out boosts and services; `months` keeps the required term. |
| `funpay_lot_details(offer_id, reviews_limit=25)` | FunPay lot details: **lot name (`title`)**, subscription type, card fields, full description and seller reviews (first page). Returns `guarantee` / `guarantee_title` and flags `guarantee_mismatch` when title and description disagree. |
| `plati_lot_details(item_id, reviews_limit=10, reviews_page=1)` | plati item details: description, price, sales, seller and reviews. Plus `price_rub`, `periods`, `option_groups` / `price_variants` (all nested options with final price), `price_min_rub` / `price_max_rub`. Beware: the catalog shows "from", the real variant price is higher — see `price_warning`. |
| `plati_lot_options(item_id)` | Only the nested options of a plati item: each group and variant with the final `price_rub` and the `modify` surcharge (e.g. "+18 USD"). |
| `get_lot_details(platform, lot_id, reviews_limit=10)` | Lot details on the chosen platform: `platform` = `funpay` or `plati`. |
| `funpay_categories(query, limit=50)` | Search FunPay sections (games) by name; returns `id` for `funpay_category_lots`. |
| `funpay_category_lots(category_id, limit=50, contains=None, months=None, sort="price")` | FunPay section lots by `id`, cheapest first. |
| `plati_categories(query="", limit=50)` | Search plati categories (games) by name; returns `id` for `plati_category_lots`. |
| `plati_category_lots(game_id, id_c=0, page=1, rows=24)` | plati category lots, paginated, price in ₽ (cheapest first). |
| `get_categories(platform, query="", limit=50)` | Categories on the chosen platform: `platform` = `funpay` or `plati`. |
| `get_category_lots(platform, category_id, limit=50, contains=None, id_c=0, page=1, months=None, sort="price")` | Category lots on the chosen platform. |
| `funpay_chips_categories(query="", limit=50)` | FunPay currency/gold categories (`/chips/<id>/`) by game name; returns `id`. |
| `funpay_chips_lots(chip_id, server=None, limit=100)` | FunPay currency lots by `id`, cheapest first; `server` filters by server name. |
| `funpay_gold(server, chip_id=0, query="world of warcraft", limit=100)` | Gold/currency of a specific server in one call: picks the category and finds the server. |
| `list_platforms(include_external=True, country=None, category=None)` | List built-in platforms and external MCPs with access, currency, status and source. |
| `platform_info(platform)` | Full platform description for the agent: access, auth, limits, capabilities, source. |
| `search_marketplace(query, platforms=None, limit=20, jp_category=None)` | Defaults to Plati and FunPay. Pass IDs for [Japan](docs/platforms.md#japan) or enabled external MCPs. |
| `compare_marketplace(query, platforms=None, limit=10, exclude_noise=True)` | Compare and rank offers across the selected platforms. |
| `external_servers(check=False)` | External MCPs from `config/external_servers.json`; `check=True` connects and shows their tools. |
| `external_tools(server_id)` | Tools of one external MCP (`tools/list`). |

Queries must be at least 3 characters long.

## External MCPs as platforms

Install the [optional modules](docs/modules.md) and enable selected profiles in a private copy of `config/external_servers.json`. You can also map an existing third-party MCP to the search role.

```bash
# what is configured
.venv/bin/python scripts/mcp_call.py external_servers
# after configuring and enabling a trusted provider
.venv/bin/python scripts/mcp_call.py external_servers check:bool=true
.venv/bin/python scripts/mcp_call.py external_tools server_id=ozon
# search an external platform (platform id from list_platforms)
.venv/bin/python scripts/mcp_call.py search_marketplace query=iphone platforms:json='["ozon"]'
```

Use a private profile for trusted providers. See [external MCP configuration](docs/external-mcp.md) for a local demo and optional administrative tools. Provider permissions determine what an upstream tool can do.

**HTTP 403 is not an empty catalog.** Check permissions and regional availability before retrying. See [provider errors, per-store SOCKS5 settings and VPNBox](docs/network.md). The bridge never switches routes automatically.

## Categories and section lots

Two steps: find a category, then fetch its lots.

- **FunPay.** `funpay_categories("steam")` returns Steam sections ("Keys", "Accounts with games", …) with `id`. `funpay_category_lots(id)` returns the section lots.
- **plati.** Categories are games from the public sitemap `plati.market/games.xml` (`/games/<slug>/<id>/`). `plati_categories("chatgpt")` returns games with `id`; `plati_category_lots(id)` paginates a game's lots via the internal catalog endpoint `asp/block_goods_category_2.asp` (`id_c` — subcategory inside a game, 0 for all). No key needed.
- **Shared.** `get_categories` and `get_category_lots` do the same for a chosen platform in one call.

## Lot details and reviews

- **plati.** `api.digiseller.com` (same engine) publicly serves item data (`api/products/<id>/data`) and reviews (`api/reviews?seller_id=&product_id=`) as JSON, no key needed. Returns the description (HTML converted to text), price, sales, good/bad review counts and paged reviews.
- **FunPay.** There is no paged reviews API, so details come from the lot page `/lots/offer?id=N`: card fields, description and seller reviews (usually ~25 per page). The price in ₽ is read from the `price_guard` field.

## Currency and gold (FunPay `/chips/`)

Gold and in-game currency of private servers live in FunPay's "Currency" section (`/chips/<id>/`), not in game sections. Three tools cover it:

- `funpay_chips_categories("world of warcraft")` → currency categories with `id` (e.g. `34` = "World of Warcraft (Free) Gold"). The list comes from `/chips/<id>/` links on the home page.
- `funpay_chips_lots(34, server="havens")` → category lots filtered by server (name substring or its `id`), cheapest first.
- `funpay_gold("havens")` → the same in one call: it finds the WoW currency category (tries `RU/EU`, `US`, `Free`, Classic, …) and returns lots of the requested server.

A currency lot contains: `server`, `server_id`, `side` (faction), `seller_name`, `seller_id`, `seller_reviews`, `amount` and `price_rub`. **Note:** in some categories the price is "per 1 gold", in others "per 1k"; the unit is taken from the label and is not recalculated.

## Subscription terms (periods)

To find and compare subscriptions by term rather than base price:

- **plati.** Search (`search.ashx`) only returns the base `initial` price, which for some items is a "new account" or 1 month. The real term price lives in the item's options. `plati_period_offers(query, months=12, enrich=25)` fetches options for the first `enrich` items and returns only those with the exact `months` term, priced for that term (`period_price_rub`), cheapest first. `nearest=True` takes the closest term if the exact one is absent. `search_plati(query, months=12)` gives the same result.
- **FunPay.** The term is in the lot title, so `months` in `search_funpay`, `funpay_category_lots`, `get_category_lots` filters lots by term mention ("12 months", "1 year", "12 MONTHS", "полгода"). Logic lives in `src/marketplace_mcp/terms.py`.
- **Shared.** `compare_offers(..., months=12)` keeps only lots with that term.

**Caveats.** `enrich` bounds the depth: if the required term is not among the first `enrich` items, it will not appear — increase `enrich` (each item is one request to plati). `compare_offers` with `months` filters by title, but the price in its response is the base one (`price_rub`); the exact term price comes from `plati_period_offers`.

## Nested options and the "from" trap

plati often shows a "from" price in the catalog, while the real cost depends on a nested option (access type, plan, term). For example lot `6001598`: catalog "from 414 ₽", but the option "ChatGPT PLUS + CODEX" costs **2163 ₽** and "ChatGPT PRO 500 (50X)" — **55 016 ₽**.

How it is computed: a variant's surcharge (`modify`, e.g. `+18 USD`) is added to the **regular** base price `prices.default.RUB` (not the discounted `prices.initial` shown in the catalog), converted at `prices.default.RUB / prices.default.USD`. The result is in each variant's `price_rub`.

- `plati_lot_options(item_id)` — options only: groups, variants, `price_rub`, `modify`, `is_default`.
- `plati_lot_details(...)` adds `option_groups`, a flat `price_variants`, `price_min_rub`/`price_max_rub` and `price_warning` when the variant minimum exceeds the catalog price.

Rule: do not trust the catalog/search price — use the `price_rub` of a specific variant.

## How the score is computed

`score = 0.7 × price + 0.3 × trust` (weights in `src/marketplace_mcp/compare.py`).

- **Price** — by rank among all offers priced in ₽. Cheaper is higher.
- **Trust** — review count (FunPay) or sales (plati), percentiled within its platform. For FunPay it is additionally multiplied by the seller rating / 5.
- Offers without a ₽ price are not ranked.

## Limitations

- Comparison ranks only ruble prices. There is no automatic currency conversion, checkout or payment. See [architecture](docs/architecture.md).

- On FunPay there is no lot search, only by game and section. Lots are often in Russian, so the `contains` text filter is optional.
- FunPay returns 429 on frequent requests. Pause 1.5 s, section cache 30 min (stored in `.cache/`).
- `funpay.com/robots.txt` disallows `/*/offer` — individual lot pages. `funpay_lot_details` only fetches one specific lot by id (no bulk crawling).
- FunPay lot-page reviews are the seller's reviews, first page only; there is no separate reviews API.
- plati category lots are sorted by price within a page; the server also returns the catalog's original order.
- plati seller data (rating with reviews) requires the partner key `guid_agent`. Without a key, seller rating in category lots is empty (price and seller name are present).
- `compare_offers` with `exclude_noise=True` (default) drops boosts and services via a stop-list in `compare.py` (`NOISE_PATTERNS`): "listens", "followers", "likes", plus "advice" articles and "popularity"/"saves" services. Latin tokens are matched on word boundaries (so `views` does not catch `reviews`); Cyrillic — by stem. The list can be extended; set `exclude_noise=False` to disable.

## Tests

Offline, on saved fixtures (no network needed):

```bash
.venv/bin/python tests/run_tests.py
```

`tests/build_fixtures.py` builds trimmed fixtures from saved site responses.

## Requirements

- Python 3.10+
- `mcp` (1.x) — MCP server.
- `funpayparsers==0.11.0` — FunPay lot parsing. Used as a dependency, library code is not vendored (license not stated in its repository).

## License

MIT — see [LICENSE](LICENSE).
