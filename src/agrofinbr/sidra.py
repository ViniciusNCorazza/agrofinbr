"""IBGE SIDRA client preserving source labels, units, and missing-value markers."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from urllib.parse import quote
import re
from .http import get_json, DataSourceError

@dataclass(frozen=True)
class SidraRow:
    value: Decimal | None
    raw_value: str
    unit: str
    fields: dict[str, str]
    labels: dict[str, str]


def sidra(path: str, *, timeout: float = 30) -> list[SidraRow]:
    """Fetch an API path such as t/1612/n1/all/v/all/p/2024/c81/all.

    Consult SIDRA metadata to choose the correct variable, product and unit.
    Non-numeric source values are preserved, never coerced to zero.
    """
    if not isinstance(path, str):
        raise TypeError("path must be a SIDRA query string")
    if len(path) > 1024:
        raise ValueError("SIDRA query must not exceed 1024 characters.")
    path = path.strip("/")
    if not re.fullmatch(r"t/[0-9]+(?:/[A-Za-z0-9,_-]+)+", path):
        raise ValueError("Use a SIDRA API path beginning with t/<table>, not a URL.")
    raw = get_json("https://apisidra.ibge.gov.br/values/" + quote(path, safe="/,_-"), timeout)
    if not isinstance(raw, list) or not raw or not isinstance(raw[0], dict) or "V" not in raw[0]:
        raise DataSourceError("Unexpected SIDRA response; check table, period and dimensions.")
    labels = {str(k): str(v) for k, v in raw[0].items()}
    out = []
    for row in raw[1:]:
        if (not isinstance(row, dict) or not isinstance(row.get("V"), str)
                or not isinstance(row.get("MN"), str)):
            raise DataSourceError("Unexpected SIDRA observation.")
        value = row["V"]
        try:
            numeric = Decimal(value)
            if not numeric.is_finite():
                numeric = None
        except InvalidOperation:
            numeric = None
        out.append(SidraRow(numeric, value, row["MN"], {str(k): str(v) for k, v in row.items() if k != "V"}, dict(labels)))
    return out
