"""Strict local JSON inputs for the whole-farm and balance analysis commands."""
import json
from pathlib import Path
from .wholefarm import Activity, CostLayers, InternalTransfer, consolidate_farm
from .diagnosis import BalanceSheet, financial_diagnosis

MAX_BYTES = 131072


def _pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Duplicate JSON key.")
        result[k] = v
    return result


def _constant(value):
    raise ValueError("Non-finite JSON number.")


def _read(path):
    try:
        selected = Path(path)
        if not selected.is_file():
            raise ValueError("Expected a regular file.")
        with selected.open("rb") as f:
            raw = f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise ValueError("Input exceeds 128 KiB.")
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_pairs,
                          parse_float=str, parse_constant=_constant)
    except (OSError, TypeError, ValueError, RecursionError):
        raise ValueError("Unable to read valid local JSON of at most 128 KiB.") from None


def _fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() or not obj.keys() <= set(required)|set(optional):
        raise ValueError("Unexpected or missing JSON fields.")
    return obj


def _costs(obj):
    return CostLayers(**_fields(obj, ("coe",), ("cot_additions","ct_additions")))


def read_whole_farm(path):
    data = _fields(_read(path), ("activities",), ("transfers","shared_costs"))
    rows = data["activities"]
    links = data.get("transfers", [])
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100 or not isinstance(links,list) or len(links)>1000:
        raise ValueError("Invalid activity or transfer collection.")
    activities = []
    for row in rows:
        a = _fields(row, ("code","external_revenue","direct_costs"), ("allocation_weight",))
        activities.append(Activity(a["code"], a["external_revenue"], _costs(a["direct_costs"]),
                                   a.get("allocation_weight",1)))
    transfers = [InternalTransfer(**_fields(t, ("supplier","recipient","value"))) for t in links]
    return consolidate_farm(activities, transfers=transfers,
                            shared_costs=_costs(data.get("shared_costs",{"coe":0})))


def read_financial_diagnosis(path):
    data = _fields(_read(path), ("opening","closing","gross_revenue","net_farm_income"),
                   ("interest_expense","unpaid_labor_management"))
    keys = ("current_assets","noncurrent_assets","current_liabilities","noncurrent_liabilities")
    return financial_diagnosis(BalanceSheet(**_fields(data["opening"],keys)),
                               BalanceSheet(**_fields(data["closing"],keys)),
                               gross_revenue=data["gross_revenue"],
                               net_farm_income=data["net_farm_income"],
                               interest_expense=data.get("interest_expense",0),
                               unpaid_labor_management=data.get("unpaid_labor_management",0))
