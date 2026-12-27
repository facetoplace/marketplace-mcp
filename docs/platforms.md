# Platform catalog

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

Built-in means this repository contains the implementation. [Optional modules](modules.md) are separately installed, disabled by default and tested for tool discovery. Discovery alone does not prove live buyer access. See the [compatibility matrix and decisions](integrations.md) for alternatives and known gaps.

The server currently accepts platform IDs, not country or category filters. Search defaults to the two built-in adapters. Specify `platforms` to include an enabled external provider. See the [roadmap](roadmap.md) for planned regional routing.
