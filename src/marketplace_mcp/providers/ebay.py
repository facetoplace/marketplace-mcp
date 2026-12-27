"""US Browse search via cunicopia-dev/ebay-mcp, not a similarly named npm package."""

SEARCH = {"ebay": ("ebay-mcp", "ebay_search")}


def listing(platform: str, item: dict) -> dict:
    seller = item.get("seller") or {}
    return {
        **item,
        "url": item.get("itemWebUrl"),
        "seller": seller.get("username") if isinstance(seller, dict) else seller,
    }
