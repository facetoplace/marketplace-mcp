#!/usr/bin/env python3
"""Универсальный запуск инструментов MCP-сервера marketplace-mcp (stdio).

Запускает сервер локально и вызывает один инструмент, печатая результат как JSON.
Удобно, когда сервер не подключён к клиенту.

Примеры:
    # список инструментов
    python scripts/mcp_call.py --list

    # аргументы как JSON
    python scripts/mcp_call.py funpay_chips_categories '{"query": "world of warcraft"}'
    python scripts/mcp_call.py funpay_chips_lots '{"chip_id": 34, "server": "havens"}'

    # аргументы как пары ключ=значение (значения приводятся к int/float/bool)
    python scripts/mcp_call.py funpay_gold server=havens limit=20
    python scripts/mcp_call.py search_plati query=diablo max_pages=1

    # принудительный тип: key:str=, key:int=, key:float=, key:bool=, key:json=
    python scripts/mcp_call.py funpay_category_lots category_id=1217 contains:str=12
    python scripts/mcp_call.py search_plati query=spotify months:float=12

    # аргументы одним JSON-объектом (флаг --json)
    python scripts/mcp_call.py --json search_plati '{"query":"spotify","months":12}'

Выход: JSON результата инструмента. Ненулевой код — при ошибке вызова.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _coerce(value: str):
    low = value.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "none"):
        return None
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return value


def _coerce_typed(value: str, typ: str):
    """Приводит значение к явно заданному типу (для key:str=, key:int= и т. п.)."""
    typ = typ.lower()
    if typ in ("str", "s", "string"):
        return value
    if typ in ("int", "i"):
        return int(value)
    if typ in ("float", "f", "num", "number"):
        return float(value)
    if typ in ("bool", "b"):
        return value.lower() in ("1", "true", "yes", "y", "да")
    if typ in ("json", "j"):
        return json.loads(value)
    raise SystemExit(f"Неизвестный тип {typ!r}: используйте str/int/float/bool/json.")


def _parse_args(argv: list[str]) -> tuple[str, dict]:
    if not argv:
        raise SystemExit("Укажите имя инструмента или --list. См. docstring.")
    use_json = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    if not argv:
        raise SystemExit("После --json укажите имя инструмента и JSON-объект.")
    tool = argv[0]
    rest = argv[1:]
    if use_json:
        if not rest:
            return tool, {}
        return tool, json.loads(rest[0])
    if not rest:
        return tool, {}
    if len(rest) == 1 and rest[0].lstrip().startswith("{"):
        return tool, json.loads(rest[0])
    args: dict = {}
    for item in rest:
        if "=" not in item:
            raise SystemExit(f"Аргумент без '=': {item!r} (нужно key=value, key:type=value или JSON)")
        key, value = item.split("=", 1)
        key, value = key.strip(), value.strip()
        if ":" in key:
            name, _, typ = key.partition(":")
            args[name.strip()] = _coerce_typed(value, typ.strip())
        else:
            args[key] = _coerce(value)
    return tool, args


async def _run(tool: str, args: dict, show_list: bool) -> int:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "marketplace_mcp.server"],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            if show_list:
                tools = await session.list_tools()
                for t in sorted(tools.tools, key=lambda x: x.name):
                    print(t.name)
                return 0
            result = await session.call_tool(tool, args)
            if not result.content:
                print("{}")
                return 0
            text = result.content[0].text
            try:
                print(json.dumps(json.loads(text), ensure_ascii=False, indent=2))
            except json.JSONDecodeError:
                print(text)
            return 1 if getattr(result, "isError", False) else 0


def main() -> None:
    argv = sys.argv[1:]
    if argv and argv[0] in ("-l", "--list", "list"):
        sys.exit(asyncio.run(_run("", {}, True)))
    tool, args = _parse_args(argv)
    try:
        sys.exit(asyncio.run(_run(tool, args, False)))
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
