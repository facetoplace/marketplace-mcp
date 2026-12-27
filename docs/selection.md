# How we select integrations

[Decision registry](integrations.csv) · [Compatibility matrix](integrations.md) · [Hall of Fame](hall-of-fame.md) · [Propose a source](../.github/ISSUE_TEMPLATE/integration.md)

Start with one buyer task in one market, not a repository name. For example: **Can a shopper in Japan find a specific pack of milk at a convenience store, see its price in JPY and open the listing without sharing a home address?** A product catalog might answer that question without proving local stock or delivery eligibility.

We evaluate the **proposed use**, not the authors. A good seller tool can be a poor choice for buyer search. A useful design can earn a place in the Hall of Fame without becoming a dependency.

## What good and bad look like

| Check | Prefer | Investigate before use | Reject this approach |
| --- | --- | --- | --- |
| Buyer access | A documented read-only listing operation | Buyer and seller tools share a server; can we isolate search? | Search requires unrelated account writes, messages or orders |
| Data and consent | Minimal permissions, explicit opt-in, isolated credentials | A hosted service receives queries; who retains them and at what cost? | Silent use of personal sessions, secret collection or bypassing access controls |
| Product identity | Stable listing or variant ID, title, source link and market | Only a product family or an expiring regional handle is available | Treating different variants, pack sizes or accessories as the same item |
| Price and availability | Currency, unit, store and price conditions are explicit | Starting prices, membership discounts or unknown stock need separate fields | Inventing a currency, calling an estimate final or converting missing prices to zero |
| Failure behavior | Empty results, access denial, throttling and partial results are distinct | A generic error needs a test and a safe diagnostic | Reporting a blocked catalog as empty or retrying through a rate limit |
| Reproducibility | Identifiable release, documented setup, fixtures and clear reuse terms | Unknown license, changing schemas, quotas or unavailable test access | Shipping code without the necessary rights or requiring an unverified executable |

An unknown is not a failure. Record what would resolve it. A serious permission or data-integrity problem cannot be offset by more stores, recent commits or GitHub stars. Reject the unsafe behavior; keep a useful read-only subset if it can be isolated and tested.

## From a proposal to a decision

1. **Find the gap.** Check the [matrix](integrations.md#compatibility-matrix) and search the CSV by canonical URL and aliases. Add a missing source as `pending` / `unreviewed`, with `checked_on` and a concrete question. Leave `reviewed_on` blank.
2. **Check the boundaries.** Identify the operation, country, data recipient, authorization, license, quota and cost. Prefer a supported buyer API. Stop if access is refused. Do not use a personal profile to make a test pass.
3. **Compare like for like.** Use the same query, market, variant, pack size and limit for both sources. Count relevant listings with usable links and comparable prices, not just rows. Record missing fields, failures and extra permissions. Prefer the existing binding unless the alternative closes a named gap or reduces risk or maintenance.
4. **Choose a verdict.** Use the outcomes below. Put the reason and the next check in the [existing CSV row](integrations.md#maintaining-decisions). Record the review date, exact release or revision and [evidence level](integrations.md#reading-the-csv) separately.

| Outcome after review | Verdict |
| --- | --- |
| Only the design, schema or documentation is useful to us | `reference` |
| No buyer use or reusable pattern, or the proposed route is unacceptable | `declined` |
| A specific prerequisite blocks evaluation, such as a partner agreement | `deferred` |
| A useful, bounded experiment is possible, but no binding ships | `candidate` |
| A dependency or explicit binding actually ships | `integrated` |

Before shipping a new external binding, pin the source, disable it by default, map the exact search tool, verify discovery and test success, empty results, conditional prices and failures with offline fixtures. Document setup, permissions and limits. For a parser, test the actual parsing boundary instead of requiring MCP discovery. See [contributing](../CONTRIBUTING.md#before-submitting).

**Example:** Two providers return milk for the same store. One lists a 900 ml carton at a regular price. The other returns a lower loyalty price for 1 L with no regular price. Keep the second listing visible, but do not use it to declare a cheaper everyday price. If the provider cannot distinguish the two price types, defer ranking until it can. Search and ranking are separate decisions.

## What to put in a review

```text
Market and buyer task:
Source, release or revision, review date:
Existing alternative and gap:
Evidence: operation, inputs, outcome and limits:
Access, data recipients, cost and reuse terms:
Verdict: what we take, what we leave out, why:
Revisit when:
```

Reopen a decision when authorization, terms, response shape, pricing or a competing source changes. One failed network request is evidence about that attempt, not a permanent verdict. If a shipped binding needs removal, change the binding and its registry entry together. Keep private logs out of reviews.
