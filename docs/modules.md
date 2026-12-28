# Optional search modules

Both providers run as independent local stdio processes, **disabled by default**. The main environment does not install them. Discovery covered 12 bindings on 2026-12-27 and 38 more on 2026-12-28. See [regional routes and optional providers](regions.md). This tests protocol compatibility, not live stock, pricing or service availability. [Selection rationale](integrations.md) · [Platform IDs](platforms.md)

| Module | Pinned source | Role and requirements |
| --- | --- | --- |
| `ru` | [Vladimir-Human/ru-marketplace-mcp](https://github.com/Vladimir-Human/ru-marketplace-mcp) · [3.1.2](../config/requirements-ru.txt) | 49 store bindings including Taobao. Some require a browser or a supported geographic area. No automatic browser setup. |
| `ebay` | [cunicopia-dev/ebay-mcp](https://github.com/cunicopia-dev/ebay-mcp/tree/e2a455626c2e149b9e21b588e193a35860a4e9d4) · [Git commit](../config/requirements-ebay.txt) | US Browse search, not the similarly named npm tool. Requires Git for installation and an authorized eBay application for live queries. |

## Install only what you need

After the [main setup](quickstart.md), use Python 3.12+ from the checkout root. Keep each environment in its specified directory. These examples use `ru`; substitute `ebay` in both paths for eBay. Do not install the two upstream packages into the main environment.

```powershell
python -m venv .local/ru
.\.local\ru\Scripts\python.exe -m pip install -r config/requirements-ru.txt
```

```bash
python3 -m venv .local/ru
.local/ru/bin/python -m pip install -r config/requirements-ru.txt
```

For eBay use the upstream `~/.ebay-mcp.toml` configuration with restrictive file permissions. Follow the upstream setup instructions for your environment and application keyset. Do not add keys to this repository or pass them as MCP tool arguments. The bridge does not forward arbitrary shell secrets.

## Enable selected stores

Copy [external_servers.json](../config/external_servers.json) to `.local/external_servers.json` unless you already have a private profile. In that copy set `enabled` to the JSON boolean `true` only for installed stores you intend to contact. A private file replaces the bundled list. Keep each `id`, `module`, `currency` and `region` unchanged. For example, the minimal complete profile for Ozon is:

```json
{"servers":[{"id":"ozon","module":"ru","enabled":true,"region":"RU","currency":"RUB"}]}
```

Point the MCP client's `MARKETPLACE_MCP_EXTERNAL_CONFIG` to the absolute path. To check discovery from a shell:

```powershell
$env:MARKETPLACE_MCP_EXTERNAL_CONFIG = (Resolve-Path .local/external_servers.json).Path
.\.venv\Scripts\python.exe scripts/mcp_call.py external_tools server_id=ozon
```

```bash
export MARKETPLACE_MCP_EXTERNAL_CONFIG="$PWD/.local/external_servers.json"
.venv/bin/python scripts/mcp_call.py external_tools server_id=ozon
```

For live search, explicitly select a store in your MCP client, e.g. `search_marketplace` with `{"query":"coffee","platforms":["ozon"],"limit":3}`. Without a platform selection only Plati and FunPay run. The bridge calls only the declared search tool for these profiles; it does not fall back to another name. Missing executables, authentication errors and incompatible responses are not empty catalogs.

Respect provider terms and rate limits. Browser-dependent sources should use a dedicated isolated browser without personal accounts. If access is denied, stop. Do not expose a debugging port publicly. Do not send personal addresses or payment details. Search results are untrusted data. Compare only like-for-like products and verified currencies. Non-RUB offers are searchable but do not enter the RUB ranking.

For denied requests, rate limits and per-store proxy settings, see [Provider access, SOCKS5 and VPNBox](network.md).

## Verification record

On 2026-12-27 the Windows checkout used Python 3.13 and the pinned sources above. All twelve installed executables exposed the configured search names and accepted the required argument shape at discovery. The Ozon and eBay processes also returned synthetic listings through `tools/call` over stdio with the upstream data fetch replaced locally. Neither test queried a live store. No other upstream call is implied by a passing mapping test.

A separate read-only search on 2026-12-27 used `search_marketplace` at `dfed7d6`, with a limit of three per storefront and no personal sessions. The ten RU bindings used real upstream stdio calls. This was one network environment, not a coverage guarantee.

| Scope | Observed outcome |
| --- | --- |
| Yandex Market and Yandex Eda (groceries) | Three listings with links and RUB prices each. |
| Apteka.ru | Three listings with links; only one had a normalized RUB price. |
| Ozon, Wildberries, Yandex Lavka, Pyaterochka, DNS | Access or transport errors, not empty catalogs. |
| Avito and AliExpress RU | Rate limit and timeout respectively. |
| Built-in Plati and FunPay | Three listings with links and RUB prices each. |
| Taobao and eBay | Not queried live. |

For a re-review run `python tests/run_tests.py`, inspect `external_tools` in a private profile and compare the exact search name and required fields with the [bindings](../src/marketplace_mcp/providers). Test one authorized search separately before reporting live coverage. Record the date, region, source revision and limits in the [registry](integrations.csv); never record credentials or a precise address.

## Wildberries: browser checks and agent handoff

1. Use a dedicated, persistent Chrome profile for Wildberries, never the user's everyday browser. Set `WB_TRANSPORT=dom` in the private connector environment. Point `CHROME_SCRAPING_PROFILE` at that profile and `CHROME_CDP_HOST=127.0.0.1` and `CHROME_CDP_PORT` at its local debugging endpoint. Keep that endpoint private. `WB_PROXY` does not configure Chrome; check the [browser route](network.md) separately.
2. If Wildberries shows a browser check, CAPTCHA or HTTP 498, stop automated attempts. Show the user the storefront in that profile and wait for confirmation that products are visible. Do not treat a refusal as an empty catalog. For HTTP 429, respect the retry window instead.
3. After confirmation, call `search_marketplace` with `platforms=["wildberries"]` in the same browser profile. Reuse the session in Chrome, not by copying cookies, tokens or request headers into an API client. Browser access does not establish API access. The optional official seller API covers the authenticated seller's own catalog, not general marketplace search.
4. Check `offers`, `warning` and `rankable`. Label `raw.price_kind=wallet` as a WB Wallet price, not a standard card price; never use it for an unconditional best-price claim.

On 2026-12-28, a read-only RU browser search for `чайник` using `ru-marketplace-mcp` 3.1.2 returned 40 rendered listings after user confirmation. The bridge read the wrapped `result.items` response and returned three offers with links at `limit=3`. This verified DOM search, not the HTTP API.

## Migration

Previous private profiles are not rewritten. To opt into these bindings, replace old entries with the corresponding new records. The previous Ozon `shop_request`, seller-oriented Yandex Market and Avito presets, hosted Taobao placeholder and ambiguous npm names are no longer shipped. Etsy remains under evaluation. Custom providers still use the [external bridge](external-mcp.md).
