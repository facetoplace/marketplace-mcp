# Community roadmap

See [regional coverage](regions.md) for what ships today. This page describes project priorities, not release dates or task assignments. A browser link is not a verified product feed.

## Current focus

We are prioritizing reliable read-only search over adding more storefront links. These are the most useful contributions right now:

| Priority | Workstream | A useful first pull request |
| --- | --- | --- |
| Now | Search reliability | Add an offline test where one store times out, another succeeds and pagination does not repeat a store. Keep errors distinct from zero matches. |
| Now | Coverage accuracy | Check one country/platform pair against `list_platforms`. Document prerequisites, currency, access mode and dated results. Flag browser-only routes separately. |
| Next | Comparable prices | Add a sanitized example and a test for package size, loyalty pricing or unknown delivery fees. Never compare unrelated units or currencies. |
| Next | Connector documentation | Walk through one read-only adapter from registration to response mapping and offline tests. Include a failure example. |
| Later | Grocery baskets and pharmacy catalogs | Propose fixtures for incomplete baskets or exact matches by strength, form and pack size. No transactions or medication substitutions. |

## How to help

1. Search existing issues for the market and platform. Join an existing task or open a [provider contribution](../.github/ISSUE_TEMPLATE/provider.md) before starting a new adapter.
2. For a new source, check the [integration registry](integrations.md) and [selection criteria](selection.md), then [suggest the connector](../.github/ISSUE_TEMPLATE/integration.md). Documentation and reproducible bug reports are welcome without code.
3. Keep each PR to one market or behavior. For code changes, include a sanitized fixture, run `python tests/run_tests.py` offline and document limitations. Never submit credentials, cookies or personal addresses.

## Community targets

The RU entries have [optional search bindings](modules.md). The three JP chains now have [experimental catalog search](platforms.md#japan). Contributions can extend category coverage, regional accuracy and validation. Check the [integration registry](integrations.md) before proposing a source.

| Country | Chain | Platform ID | First read-only task |
| --- | --- | --- | --- |
| 🇷🇺 RU | [Яндекс Лавка / Yandex Lavka](https://lavka.yandex.ru/) | `yandex_lavka` | Investigate grocery search by delivery area. Return pack size and RUB price separately from delivery fees. |
| 🇷🇺 RU | [Пятёрочка / Pyaterochka](https://5ka.ru/) | `pyaterochka` | Identify the store or delivery area behind an offer. Distinguish regular prices from promotions and loyalty prices. |
| 🇯🇵 JP | [FamilyMart / ファミリーマート](https://www.family.co.jp/goods.html) | `familymart` | Find prepared meals by Japanese name. Preserve the original name, JPY price and listed sales region. |
| 🇯🇵 JP | [7-Eleven / セブン‐イレブン](https://www.sej.co.jp/products/) | `seven_eleven` | Match a product to its regional listing. Distinguish tax-inclusive and pre-tax prices. |
| 🇯🇵 JP | [Lawson / ローソン](https://www.lawson.co.jp/recommend/original/) | `lawson` | Search convenience-store food by category. Capture sale dates and regional restrictions when provided. |

**Pick a small task.** Follow the [contribution guide](../CONTRIBUTING.md#pick-a-community-target) to document a permitted source, contribute a sanitized fixture, test a parser or implement search. Catalog presence does not prove in-store stock. Report unknown stock or fees as unknown, not zero. Checkout and payment are out of scope.

**International chains:** propose each additional country separately, using the chain ID and country code together. Reuse parsing where possible, but verify the local source, language, currency, taxes and availability independently. Japanese coverage does not imply worldwide coverage.

## Markets to explore

| Markets | Help wanted |
| --- | --- |
| 🇹🇼 TW · 🇹🇭 TH | Identify a permitted convenience-store catalog and document local taxes and availability for one chain. |
| 🇮🇳 IN | Propose a retailer beyond Amazon and Flipkart, with an INR price example and delivery constraints. |
| 🇰🇷 KR · 🇲🇽 MX · 🇧🇷 BR | Evaluate read-only search for Coupang or Mercado Libre / Livre in one market. Verify currency and redirects. |
| 🇦🇪 AE · 🇸🇦 SA · 🇪🇬 EG · 🇳🇬 NG · 🇰🇪 KE | Check local Noon or Jumia coverage. Document whether a supported buyer API exists before replacing a browser link. |
| 🇺🇸 US · 🇩🇪 DE · 🇮🇷 IR | Verify an authorized eBay US, Logimu or idealo search, or confirm Digikala price units. Share only sanitized evidence. |

A successful query in one market does not verify other countries. Keep a browser route labeled as such until a permitted direct search is demonstrated.
