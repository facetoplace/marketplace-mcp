# Open integration registry

**[Browse all decisions in the searchable CSV](integrations.csv)** · [Installed platform IDs](platforms.md) · [Module setup](modules.md) · [Suggest a source](../.github/ISSUE_TEMPLATE/integration.md)

The CSV is the decision log's source of truth. Search for an owner, storefront or direction before proposing another source. This page summarizes the selection; a listed repository is not necessarily a dependency. The registry is not loaded as executable configuration.

Use the [selection criteria](selection.md) to compare alternatives. The [Hall of Fame](hall-of-fame.md) highlights specific practices, including projects we have not integrated. For projects covering multiple stores, `live` describes a documented attempt, not success across all bindings. Check the [per-store outcomes](modules.md#verification-record).

## Compatibility matrix

| Direction | Selected for search | Other projects worth comparing | Gap or reason not to integrate |
| --- | --- | --- | --- |
| Ozon · RU | `ru` → `ozon_search` | `eduard256/shopper-mcp`, `neosheps/ozon-shopping-mcp` | The old generic request binding is not the current documented search interface. Compare browser requirements and price accuracy. Seller APIs do not replace catalog search. |
| Wildberries, Yandex Market, Avito · RU | `ru` → `wb_search`, `yandex_search`, `avito_search` | `YegorMy/marketplace-mcp`, `Ascard/mcp-avito` | Previous merchant/account templates are not proof of public product discovery. Test destination and inactive ads. |
| Groceries · RU | `ru` → `lavka_search`, `pyaterochka_search`, `yandex_eda_search` | Local store or partner APIs welcome | Check store, pack size, regular versus conditional prices and delivery coverage. Not an order quote. |
| Electronics and pharmacy · RU | `ru` → `dns_search`, `apteka_search` | Regional catalogs welcome | Check retail stock and distinguish starting prices; no substitutions or purchases. |
| China and cross-border | `ru` → `taobao_search` (CNY), `aliexpress_search` (RUB); private JD and AliExpress CA | `zen-studio-labs/taobao-tmall-mcp`, `goesByhc/cn-scraper-mcp` | Compare local versus hosted access, Chinese search terms, shipping and CAD pricing. 1688 remains browser-only. |
| eBay · US | `ebay` → `ebay_search` | `eBay/npm-public-api-mcp` for API reference | Dedicated Browse search instead of a generic API caller or a seller OAuth session. Verify live results with an authorized app. |
| Digital goods | Native `funpay` with `funpayparsers`; native `plati` | `LIMBODS/FunPayAPI`, `Ernieleo/digiseller-api-python` | Do not add seller automation to browse public listings. |
| Etsy | Private `aserper/etsy-mcp` | `administrativetrick/etsy-mcp-server` | Old unverified npm alias removed. Verify official authorization, package identity and search-only permissions. |
| Amazon, Flipkart and Walmart | India module; Logimu with authorization; private Keepa history | Kompy | Separate price history from current quotes and check quotas. |
| Resale and regional comparison | Private secondhand and mercadillo; optional idealo and Digikala | [Verification limits](regions.md) | Need market-specific examples, account boundaries and currency units. |
| Convenience stores · JP | Official FamilyMart, 7-Eleven and Lawson category pages | [Coverage](platforms.md#japan) | First page only. No branch inventory or delivery claims. |
| Retail · JP | Rakuten Ichiba Desktop search | Official Item Search API | Requires authorized credentials for API search. |

## Reading the CSV

One row per canonical project, not one row per fork mention or store. `markets` and `modules` are semicolon-separated. `modules` lists only shipped platform IDs. `direction` describes the relevant use, not every upstream feature. A blank field means unknown or not applicable.

| Verdict | Meaning |
| --- | --- |
| `pending` | Not reviewed. The reason records what to check first. |
| `candidate` | Suitable for a focused experiment; no runtime binding yet. |
| `reference` | Useful design, data model or API documentation. No code adopted. |
| `deferred` | A specific prerequisite is missing, such as account isolation or costs. |
| `declined` | Not a fit for the current buyer-search scope. Not a judgment of project quality. |
| `integrated` | Dependency or explicit binding shipped. It may be disabled or require credentials. |

`checked_on` records intake or the latest check. `reviewed_on` is the decision date, blank for `unreviewed`. Evidence is deliberately separate: `metadata` is initial screening of project descriptions, `readme` is documentation review, `discovery` means a real MCP process listed the expected tool, `fixture` means a local result was tested, and `live` requires an actual authorized query with a documented outcome. None is a security audit. The GitHub `revision`, `stars`, `last_push` and `license_hint` are a snapshot, **not** installation pins, legal clearance or a popularity ranking. A release may differ from the reviewed default branch.

## Maintaining decisions

1. Search the CSV by repository URL and aliases. For a missing project add its public URL, markets, direction, intake date, `unreviewed`, `pending` and a specific question. Do not invent dates or use zero for unknown stars.
2. Review the smallest buyer operation first. Record the evidence and exact reason, including what would change the decision. Prefer well-scoped, documented, maintainable interfaces over broad access or stars. Never publish session data.
3. Update the existing row on re-review. Put the previous and new verdict and reason in the PR; Git history preserves old snapshots. Update the matrix when the selected route changes. A new binding needs a pinned install source, disabled profile, fixture tests and documentation.
4. Run `python tests/run_tests.py`. The offline checks enforce unique sources, dates, verdicts and agreement between integrated IDs and the shipped profiles. A registry entry alone never installs or enables software.
