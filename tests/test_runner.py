import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("mcp_call", ROOT / "scripts" / "mcp_call.py")
mcp_call = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcp_call)


def test_parse_kv_default_coercion():
    tool, args = mcp_call._parse_args(["funpay_gold", "server=havens", "limit=20"])
    assert tool == "funpay_gold"
    assert args == {"server": "havens", "limit": 20}


def test_parse_typed_string_keeps_numeric_string():
    tool, args = mcp_call._parse_args(
        ["funpay_category_lots", "category_id=1217", "contains:str=12"])
    assert tool == "funpay_category_lots"
    assert args["category_id"] == 1217
    assert args["contains"] == "12"  # раньше превращалось в int и ломало вызов


def test_parse_typed_float_and_bool():
    _, args = mcp_call._parse_args(["x", "months:float=12", "flag:bool=yes"])
    assert args["months"] == 12.0
    assert args["flag"] is True


def test_parse_json_object_and_flag():
    _, args = mcp_call._parse_args(["search_plati", '{"query": "spotify", "months": 12}'])
    assert args == {"query": "spotify", "months": 12}
    _, args2 = mcp_call._parse_args(["--json", "search_plati", '{"query": "spotify"}'])
    assert args2 == {"query": "spotify"}
