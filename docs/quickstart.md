# Quick start

Run the following commands from a checkout of `facetoplace/marketplace-mcp`. Use Python 3.10 or newer. The virtual environment does not need to be activated.

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/mcp_call.py --list
.\.venv\Scripts\python.exe scripts/mcp_call.py list_platforms include_external=false
.\.venv\Scripts\python.exe tests/run_tests.py
```

## Linux and macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/mcp_call.py --list
.venv/bin/python scripts/mcp_call.py list_platforms include_external=false
.venv/bin/python tests/run_tests.py
```

The catalog should list `plati` and `funpay`. The command-line helper starts a temporary MCP process. These checks use local data and a test MCP, not live listings. A live query such as `search_plati query=steam max_pages=1` needs network access.

## Connect an MCP client

For clients using an `mcpServers` configuration, replace both absolute paths below. Use `.venv/Scripts/python.exe` on Windows. The `PYTHONPATH` entry is required because the package is in `src/`.

```json
{
  "mcpServers": {
    "marketplace-mcp": {
      "command": "/absolute/path/marketplace-mcp/.venv/bin/python",
      "args": ["-m", "marketplace_mcp.server"],
      "env": {"PYTHONPATH": "/absolute/path/marketplace-mcp/src"}
    }
  }
}
```

The server waits for MCP messages on stdin. It does not open a web port. To try third-party sources, follow the [external provider guide](external-mcp.md).
