# Search by market

The catalog contains 80 platform IDs and 148 country/platform pairs in 45 markets. Counts include disabled modules and browser links, not 80 verified product feeds. The market is not a delivery address.

1. Call `list_regions()` for country codes, categories, currencies and counts by mode.
2. Call `list_platforms(country="JP", category="convenience")` for routes, input constraints and supported Japanese categories. Without filters, stdio retains its original platform metadata format.
3. Call `search_region(country="JP", category="convenience", query="鮭", jp_category="onigiri", limit=2)`. Use `next_offset` as `offset` until null. Each page visits up to three enabled routes; `limit` is per store (1–10). There is a 20-second page wait; running requests may finish later.

On [Ecosystem](ecosystem.md), prefix these names with `marketplace_`. Use `marketplace_search` for one store, e.g. `{"platform":"amazon","country":"IN","query":"kettle"}`. Check `tools/list` on the actual deployment.

| Mode | Meaning |
| --- | --- |
| `native`, `catalog` | Built-in search. Japanese chains cover selected public category pages, not branch inventory. |
| `module`, `hosted_mcp` | Configured subprocess or fixed remote provider. Discovery is not proof of stock or access. |
| `desktop` | `desktop_required` gives a link, not offers. Ask before opening a separate profile; enter the query if `manual_search` is true. |
| `local_mcp` | Private stdio only. Regional calls return `explicit_search_required`; confirm browser use or fees before individual search. |
| `not_configured` | Disabled or missing. Listed separately, not paged as an active store. |

Inspect every result even on `complete`. A timeout, challenge, `parser_drift` or missing credentials is not a zero-result search. Regional search admits six store calls per process. A timed-out call keeps its slot until it finishes. When all slots are occupied, new store calls return `busy` without queuing. Keep successful results and offer to try the affected stores later. Do not mix currencies, treat historical prices as offers, or retry blocked sessions automatically.

## Coverage and setup

- **RU / CN / eBay:** [Install the optional modules](modules.md) and enable selected profiles in a private copy. The 49 `ru` profiles include Taobao. Try `RU` / `groceries` / `молоко`. CIAN needs a deal and numeric region (`rent:1`); Детский мир needs a category alias (`pups`). Browser-dependent stores such as Wildberries remain Desktop routes in regional search; local `search_marketplace` can use the installed module directly. Only eBay US supports module search.
- **JP:** [Convenience stores and Rakuten](platforms.md#japan). Rakuten is a browser handoff.
- **IN:** Amazon.in and Flipkart use an optional isolated module. From the checkout root, after the main setup, run:

```powershell
python -m venv .local/india
.local/india/Scripts/python -m pip install -r config/requirements-india.txt
$env:MARKETPLACE_INDIA_ENABLED = '1'
.venv/Scripts/python scripts/mcp_call.py search_region country=IN category=electronics query=kettle limit=2
```

On Unix use `bin/python` and `export MARKETPLACE_INDIA_ENABLED=1`. Set the flag in the MCP server environment. Review third-party terms and quotas before enabling public use.

- **Hosted:** `MARKETPLACE_IDEALO_TOKEN` enables idealo (DE, AT, GB, FR, IT, ES). `MARKETPLACE_LOGIMU_TOKEN` enables Walmart US and Amazon (US, GB, DE, CA, AU, FR, IT, ES, JP, MX, BR). Supply authorized bearer tokens only in the service environment. `MARKETPLACE_DIGIKALA_ENABLED=1` opts into Digikala (IR, toman). Without opt-in these routes return Desktop links.
- **Private stdio:** Add only trusted, separately installed executables to the file selected by `MARKETPLACE_MCP_EXTERNAL_CONFIG`. This replaces the default file. Example: `{"servers":[{"id":"local_etsy","command":"/absolute/path/to/trusted-etsy-server","enabled":true}]}`. Use `search_marketplace(query="tea", platforms=["etsy"], country="US")`. Other reserved IDs: `local_india`, `local_ali_ca`, `local_jd_taobao` (JD only), `local_mercadillo` (ES), `local_secondhand` (US; Facebook needs `City, ST:query`), `local_keepa` (US ASIN, history only). These experimental mappings have synthetic tests, not verified live responses. Never put personal sessions on the gateway.
- **Browser only:** examples include 1688, Xiaohongshu, Mercado Libre, Shopee, Lazada, Coupang, Trendyol, Noon, Jumia and Kaspi. A fixed link does not imply that a particular search URL, locale or account works.

## Checks on 2026-12-28

Local India search returned two priced INR listings with links per store for `kettle`. RU grocery search returned two Magnit offers; Perekrestok was unavailable and VkusVill required verification (403). Logimu discovery worked but unauthenticated search returned 401. Digikala discovery worked but no successful search was verified. See the [decision log](integrations.csv) for source-level evidence and [network guide](network.md) for access errors.
