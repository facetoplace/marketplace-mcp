# External MCP providers

For the bundled `ru` and `ebay` profiles, follow [module setup](modules.md). This page describes **custom** providers. A declared search tool must exist by its exact name; automatic detection is used only without a mapping.

The bridge is a client of other MCP servers. It can launch local programs or connect to a configured Streamable HTTP URL. **Treat a provider configuration as executable code.** Review the command, arguments, tool roles, permissions and destination before enabling anything. All [bundled templates](../config/external_servers.json) are disabled.

## Test with a local provider

Save the following JSON as `.local/external_servers.json` in the checkout. Create `.local` if needed. Replace both paths with absolute paths to your environment and the [included test provider](../tests/stub_mcp_server.py). On Windows use forward slashes and `.venv/Scripts/python.exe`.

```json
{
  "servers": [{
    "id": "demo",
    "title": "Offline demo",
    "transport": "stdio",
    "command": "/absolute/path/marketplace-mcp/.venv/bin/python",
    "args": ["/absolute/path/marketplace-mcp/tests/stub_mcp_server.py"],
    "enabled": true,
    "currency": "RUB",
    "region": "RU",
    "roles": {"search": "search_products"}
  }]
}
```

Set `MARKETPLACE_MCP_EXTERNAL_CONFIG` to the profile's absolute path in the environment of the MCP process. This **replaces**, rather than merges with, the template list. Built-in adapters remain available.

```powershell
$env:MARKETPLACE_MCP_EXTERNAL_CONFIG = (Resolve-Path .local/external_servers.json).Path
.\.venv\Scripts\python.exe scripts/mcp_call.py external_tools server_id=demo
```

```bash
export MARKETPLACE_MCP_EXTERNAL_CONFIG="$PWD/.local/external_servers.json"
.venv/bin/python scripts/mcp_call.py external_tools server_id=demo
.venv/bin/python scripts/mcp_call.py search_marketplace query=demo platforms:json='["demo"]' limit=2
```

The demo returns two synthetic offers for this search. `external_servers` lists profiles without connecting; `check=true` contacts **all enabled providers**. Use `external_tools` for just one provider.

## Replace the demo

- Use a unique `id`, also used as the platform selector. Avoid the built-in names. Set `enabled` explicitly; omitted values default to true.
- For `stdio` supply `command` and `args`. For `http` supply `url`. Only use a trusted provider with read-only access. Keep personal configuration outside tracked files; do not put credentials in examples, prompts or logs.
- Map `roles.search` to an inspected tool. Without a mapping the bridge guesses from tool names and schemas. For nonstandard arguments use `role_args.search`, for example `{"keyword":"{query}"}`. Inspect the provider's required arguments before testing.
- Set `currency` only when it is a reliable default. A returned currency takes precedence. `search_marketplace` preserves original prices; [comparison](architecture.md) requires a ruble amount.
- Use a restricted account. Mapping a tool as search is not a security boundary. Do not share a profile with access to checkout, account management or payment tools.

## Local administration

`external_call` and `register_external_server` are not exposed by default. Setting `MARKETPLACE_MCP_ADMIN_TOOLS=1` before startup allows arbitrary calls on enabled providers and changes to the selected configuration, including program commands. Use only in an isolated, trusted local session with a private profile. Never enable this mode for a shared client or hosted service.
