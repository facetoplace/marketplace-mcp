"""Explicit read-only search bindings for independently installed MCPs."""

import os
from pathlib import Path

from . import ebay, ru

MODULES = {"ru": ru, "ebay": ebay}


def binding(module: str, platform: str) -> tuple[str, str]:
    provider = MODULES.get(module)
    if provider is None or platform not in provider.SEARCH:
        raise ValueError(f"Unknown search binding: {module}/{platform}")
    executable, tool = provider.SEARCH[platform]
    directory = Path(__file__).resolve().parents[3] / ".local" / module
    command = directory / (f"Scripts/{executable}.exe" if os.name == "nt" else f"bin/{executable}")
    return str(command), tool


def search_arguments(module: str, platform: str, schema: dict, query: str, limit: int | None) -> dict:
    props = schema.get("properties", {})
    if module == "ru" and platform == "cian":
        deal, _, region = query.partition(":")
        if "deal" not in props or "region" not in props or not ru.valid_input(platform, query):
            raise ValueError("cian: use deal:region, e.g. rent:1 (Moscow) or sale:2 (St Petersburg)")
        arguments = {"deal": deal, "region": region}
    elif module == "ru" and platform == "detmir":
        if "alias" not in props or not ru.valid_input(platform, query):
            raise ValueError("detmir: use a category alias such as pups, not free text")
        arguments = {"alias": query}
    else:
        if props.get("query", {}).get("type") != "string":
            raise ValueError(f"{platform}: incompatible query schema")
        arguments = {"query": query}
    if limit and "limit" in props:
        maximum = props["limit"].get("maximum", 50 if module == "ebay" else 100)
        arguments["limit"] = min(limit, maximum)
    if platform == "avito" and "include_inactive" in props:
        arguments["include_inactive"] = False
    return arguments


def search_rows(module: str, platform: str, data) -> list[dict]:
    if not isinstance(data, dict) or data.get("error") or data.get("status") == "error":
        raise ValueError(f"{platform}: provider rejected search; check access and configuration")
    if data.get("status") == "no_results":
        return []
    items = data.get("items")
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError(f"{platform}: incompatible search response (expected items)")
    return [MODULES[module].listing(platform, item) for item in items]
