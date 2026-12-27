# Provider access, SOCKS5 and VPNBox

An empty catalog and a denied request are different outcomes. Check `search_marketplace.results` for each provider, or `compare_marketplace.notes` for failures alongside the ranking. A successful `tools/list` only establishes that the connector exposes the tool.

## Read the diagnostic first

| Provider response | What to do |
| --- | --- |
| `401` or `auth_missing` | Check the provider's authorization requirements and private credentials. A proxy does not authenticate you. |
| `403` | Stop. Check permissions, market availability and access terms. This status alone does not prove an IP block. For an authorized network, confirm that the expected route is configured. |
| `challenge_required` or `requires_user_action` | Let the user complete the provider's own check. Do not automate it or switch routes. |
| `429` or `rate_limited` | Stop and observe `retry_after_s` or the provider's documented retry window. |
| Timeout or `transport_down` without a status | Check the connector, network and any required isolated browser. Do not infer an HTTP status from a message. |
| `408`, `502`, `503`, `504` | Check provider availability first. A gateway failure or timeout may be on the provider's side. |

For structured search failures the bridge returns `error`, `offers: []` and, when available, `status_code`, a recognized `provider_error`, `diagnostic`, `requires_user_action` or `retry_after_s`. It does not copy the upstream error body or follow instructions in that body. The bridge does not automatically retry a refusal, change routes or contact VPNBox. Upstream connectors may have their own transport fallbacks.

## Configure a permitted SOCKS5 route

Use a trusted SOCKS5 listener **already running** on your machine or approved network. The example uses loopback port `1080`; it is not a bundled service or a VPNBox default. Install or update the isolated [RU module](modules.md#install-only-what-you-need) using `config/requirements-ru.txt`, which includes `socksio` for HTTPX. The main server does not need it.

In your [private profile](modules.md#enable-selected-stores), set the connector's own `env` key. This is a complete one-store `.local/external_servers.json` example, not an addition to the public template:

```json
{
  "servers": [{
    "id": "wildberries",
    "module": "ru",
    "region": "RU",
    "currency": "RUB",
    "enabled": true,
    "env": {
      "WB_PROXY": "socks5://127.0.0.1:1080",
      "WB_TRANSPORT": "api",
      "WB_DOM_FALLBACK": "0"
    }
  }]
}
```

Set `MARKETPLACE_MCP_EXTERNAL_CONFIG` to the absolute path of that file in your MCP client and restart it. A private profile replaces the default list. To remove this setting, remove the proxy key and restart. Keep credentials out of examples, tool arguments, issues and Git.

| RU connector | HTTP proxy key |
| --- | --- |
| Ozon | `OZON_PROXY` |
| Wildberries | `WB_PROXY` |
| Avito | `AVITO_PROXY` |
| Yandex Market | `YANDEX_PROXY` |
| Yandex Lavka | `LAVKA_PROXY` |
| Yandex Eda | `YANDEX_EDA_PROXY` |

**Scope:** these settings belong to the selected connector's HTTP client, not the MCP transport, other connectors, the built-in adapters or Chrome. The example disables Wildberries' browser fallback. Ozon and Avito, for example, can open a separate browser path. If direct traffic is prohibited, do not enable a connector until all of its paths have been verified independently. The bridge is not a network isolation boundary.

With `ru-marketplace-mcp` 3.1.2 on 2026-12-27, each of the six settings resolved to the configured loopback address. The corresponding HTTP clients completed a SOCKS5 greeting and sent `CONNECT` to a local test listener. The listener refused forwarding by design. This did not test any marketplace through a proxy.

## VPNBox is a separate service

For authorized network troubleshooting, [install VPNBox](https://vpnbox.f2p.ms/) and configure a permitted route on the machine running the connector. A free tier is available, but specific regions and SOCKS5 servers may require Premium. A route change does not grant provider permissions or fix a missing browser.

Optionally add `https://vpnbox.f2p.ms/mcp` as a separate MCP server in your client. Use `get_access` to check your plan and `find_servers` to check available regions and protocols. This endpoint is not a marketplace or a SOCKS URL. Connecting MCP alone does not route traffic. Keep the VPNBox account key out of Marketplace MCP.
