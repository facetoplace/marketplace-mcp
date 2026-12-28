# Roadmap

This is a design plan. Only the [platform catalog](platforms.md) describes current support.

## Community targets

The RU entries have [optional search bindings](modules.md). The three JP chains now have [experimental catalog search](platforms.md#japan). Contributions can extend category coverage, regional accuracy and validation. Check the [integration registry](integrations.md) before proposing a source.

| Country | Chain | Proposed ID | First read-only task |
| --- | --- | --- | --- |
| RU | [Яндекс Лавка / Yandex Lavka](https://lavka.yandex.ru/) | `yandex_lavka` | Investigate grocery search by delivery area. Return pack size and RUB price separately from delivery fees. |
| RU | [Пятёрочка / Pyaterochka](https://5ka.ru/) | `pyaterochka` | Identify the store or delivery area behind an offer. Distinguish regular prices from promotions and loyalty prices. |
| JP | [FamilyMart / ファミリーマート](https://www.family.co.jp/goods.html) | `familymart` | Find prepared meals by Japanese name. Preserve the original name, JPY price and listed sales region. |
| JP | [7-Eleven / セブン‐イレブン](https://www.sej.co.jp/products/) | `seven_eleven` | Match a product to its regional listing. Distinguish tax-inclusive and pre-tax prices. |
| JP | [Lawson / ローソン](https://www.lawson.co.jp/recommend/original/) | `lawson` | Search convenience-store food by category. Capture sale dates and regional restrictions when provided. |

**Pick a small task.** Follow the [contribution guide](../CONTRIBUTING.md#pick-a-community-target) to document a permitted source, contribute a sanitized fixture, test a parser or implement search. Catalog presence does not prove in-store stock. Report unknown stock or fees as unknown, not zero. Checkout and payment are out of scope.

**International chains:** propose each additional country separately, using the chain ID and country code together. Reuse parsing where possible, but verify the local source, language, currency, taxes and availability independently. Japanese coverage does not imply worldwide coverage.

**Next regional targets:** add convenience stores in Taiwan and Thailand, expand India and validate automated search beyond [Desktop links](regions.md) in South Korea, Latin America, the Gulf and Africa. Start with one country and one buyer task. For eBay, validate regional redirects and displayed currency before claiming live coverage.

## Implementation stages

1. **Country and category routing.** Keep one adapter per provider. Map country codes to provider IDs, supported categories, currencies and languages separately. Extend the existing regional catalog; distinguish marketplace region from the delivery address. Use city or postal area before requesting a precise address.
2. **Comparable offers.** Preserve provider identifiers, original prices, quantities, units, availability, timestamps and delivery costs. Do not rank unrelated package sizes or currencies together. Report missing costs instead of assuming zero.
3. **Groceries and prepared food.** Compare basket totals including delivery fees, minimum order amounts, substitutions and available time slots. Report missing items separately.
4. **Pharmacy catalog.** Search by the requested product, strength, form and package size. Keep availability lookup separate from medical advice, substitutions and purchases.
5. **Hosted access and orders.** Design authenticated HTTP access separately from local stdio. Keep account actions private. Preparing a basket is not permission to place an order or pay; require a fresh quote and explicit confirmation before any purchase.
