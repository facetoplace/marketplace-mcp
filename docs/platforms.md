# Platform catalog

See [regional discovery](regions.md) for all 80 IDs and 45 markets. The examples below cover the original profiles and Japan.

`list_platforms(include_external=false)` lists built-in adapters. With external entries included, check `enabled` before using a template. A region describes the configured market, not a guarantee of stock, shipping or account eligibility.

| Market | Platform ID | Category | Currency | Distribution |
| --- | --- | --- | --- | --- |
| RU / global | `plati` | Digital goods, subscriptions | RUB | Built in |
| RU / global | `funpay` | Games, digital goods, in-game currency | RUB | Built in |
| RU | `ozon`, `wildberries`, `yandex_market`, `aliexpress` | General retail | RUB | Optional `ru` |
| RU | `avito` | Classifieds | RUB | Optional `ru` |
| RU | `yandex_lavka`, `pyaterochka`, `yandex_eda` | Grocery catalogs | RUB | Optional `ru` |
| RU | `dns` | Electronics | RUB | Optional `ru` |
| RU | `apteka` | Pharmacy catalog | RUB | Optional `ru` |
| CN | `taobao` | Taobao / Tmall | CNY | Optional `ru` |
| US | `ebay` | General retail, resale | USD | Optional `ebay` |
| JP | `seven_eleven`, `familymart`, `lawson` | Convenience stores | JPY | Built-in category search |
| JP | `rakuten` | Rakuten Ichiba | JPY | Built-in Desktop link |

Built-in means this repository contains the implementation. [Optional modules](modules.md) are separately installed, disabled by default and tested for tool discovery. Discovery alone does not prove live buyer access. See the [compatibility matrix and decisions](integrations.md) for alternatives and known gaps.

Search defaults to Plati and FunPay. Specify `platforms` to include Japan or enabled external providers.

## Japan

For local `search_marketplace`, pass `{"platforms":["seven_eleven","familymart","lawson"],"query":"onigiri","limit":3}`. For a specific keyword, add `jp_category`, e.g. `{"platforms":["lawson"],"query":"鮭","jp_category":"onigiri"}`. Use `platform_info` for each store's categories. `category_required` lists supported categories; it does not mean no matches.

Only one public category page per store is searched, cached for 15 minutes. The default catalog is not a nationwide inventory. Use Japanese names, inspect `notes` for sales areas, exceptions and launch dates, and check the product URL. Prices include displayed tax; fractional yen are preserved. `stock: null` means unknown. No RUB ranking. Missing recognizable prices produce `parser_drift`, not zero results.

On 2026-12-28 a local `onigiri` search returned two priced listings per chain at limit 2. Other category paths are experimental. Rakuten returns `desktop_required` with a search URL, not parsed offers. Its official API is not enabled.
