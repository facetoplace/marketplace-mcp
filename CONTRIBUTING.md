# Contributing to Marketplace MCP

Start with the [quick start](docs/quickstart.md) and [current platform catalog](docs/platforms.md). A provider must be useful to a buyer: seller inventory access alone does not demonstrate buyer search.

## Agent-assisted contributions

The [Ecosystem contribution policy](config/ecosystem-contributions.json) limits agent-assisted draft PRs to this public upstream, the listed paths and a dedicated `marketplace/<slug>` branch. This is not a restriction on ordinary human contributions. Run offline tests, use synthetic or sanitized fixtures and document regional limitations. Review the entire commit history and authorship before publishing a branch. Never include customer searches, personal data, private code, browser sessions or secrets.

Neron checks the registered policy against this file on the upstream base branch. Approve a push and a draft PR separately. No automatic merge. When the policy or public status cannot be verified, keep the changes local.

## Pick a community target

Choose a [chain and country](docs/roadmap.md#community-targets) or propose a new pair. Search existing issues for the chain ID and country first. If someone is already working on it, offer a specific contribution there. Otherwise open a **Provider contribution** issue, for example `[JP] familymart: regional product fixtures`.

One small contribution is enough: document a permitted buyer data source and its limits, translate product fields, add a synthetic example with expected output, or implement read-only search. Include the country and scope in your PR and link the issue. If access is blocked or requires a partnership, document that constraint rather than bypassing it.

## Propose a provider

Check the [open registry](docs/integrations.md) and apply the [selection criteria](docs/selection.md). Use the [source issue template](.github/ISSUE_TEMPLATE/integration.md) to propose a reference, report a missing repository, request a re-review or nominate a practice for the [Hall of Fame](docs/hall-of-fame.md). A reference does not need a working adapter. Add new unreviewed sources as `pending` in [integrations.csv](docs/integrations.csv).

Include the platform ID, countries, categories, currency, supported operations, authorization requirements, upstream documentation and rate limits. Explain whether the data describes a listing, a variant, a final quote or an estimate. Prefer a supported buyer API. Respect the provider's access rules, licenses and rate limits.

- **Existing MCP:** follow the [external guide](docs/external-mcp.md). Submit a disabled, credential-free template with explicit search mapping. State separately whether discovery, search and details have been tested.
- **Native adapter:** isolate the provider client and parsing in `src/marketplace_mcp/`. Add metadata in `registry.py` and wire search and comparison in `server.py`. Keep site-specific parsing out of the ranking code.
- **New market:** reuse an existing provider where possible. Put proposals in the [roadmap](docs/roadmap.md). Update [the catalog](docs/platforms.md) only when a template or adapter ships, including its status and regional limits.

## Before submitting

1. Add `test_*` functions to `tests/test_*.py`. Use synthetic or sanitized fixtures; include empty results, failure cases and prices with currency. No live account should be needed.
2. Run `python tests/run_tests.py` and `python scripts/mcp_call.py --list` using the project environment.
3. Update the relevant guide and translated tool references. Mark unimplemented work as planned.
4. Check `git diff --cached --check` and `git diff --cached --name-only`. Never include private profiles, chat exports, access tokens, cookies, personal addresses or raw account data.
