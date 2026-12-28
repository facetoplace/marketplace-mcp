"""US Browse search via cunicopia-dev/ebay-mcp, not a similarly named npm package."""

SEARCH = {"ebay": ("ebay-mcp", "ebay_search")}

SITES = {
    "US": ("www.ebay.com", "USD"), "CA": ("www.ebay.ca", "CAD"), "GB": ("www.ebay.co.uk", "GBP"),
    "AU": ("www.ebay.com.au", "AUD"), "AT": ("www.ebay.at", "EUR"), "BE": ("www.benl.ebay.be", "EUR"),
    "CH": ("www.ebay.ch", "CHF"), "DE": ("www.ebay.de", "EUR"), "ES": ("www.ebay.es", "EUR"),
    "FR": ("www.ebay.fr", "EUR"), "IE": ("www.ebay.ie", "EUR"), "IT": ("www.ebay.it", "EUR"),
    "NL": ("www.ebay.nl", "EUR"), "PL": ("www.ebay.pl", "PLN"), "HK": ("www.ebay.com.hk", "HKD"),
    "MY": ("www.ebay.com.my", "MYR"), "PH": ("www.ebay.ph", "PHP"), "SG": ("www.ebay.com.sg", "SGD"),
    "TW": ("www.ebay.com.tw", "TWD"),
}


def listing(platform: str, item: dict) -> dict:
    seller = item.get("seller") or {}
    return {
        **item,
        "url": item.get("itemWebUrl"),
        "seller": seller.get("username") if isinstance(seller, dict) else seller,
    }
