"""HTTPS-only access to the official BCB and IBGE public JSON endpoints."""
import json
import math
import re
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener

MAX_RESPONSE_BYTES = 20_000_000
MAX_NUMBER_TOKEN = 256
_ENDPOINTS = {
    "api.bcb.gov.br": re.compile(r"/dados/serie/bcdata\.sgs\.[1-9][0-9]*/dados"),
    "apisidra.ibge.gov.br": re.compile(r"/values/t/[0-9]+(?:/[A-Za-z0-9,_-]+)+"),
}


class DataSourceError(RuntimeError):
    """An official service returned an error or an unexpected payload."""


def _validate_url(url: str) -> None:
    if (not isinstance(url, str) or len(url) > 4096 or not url.isascii()
            or any(ord(c) <= 32 or ord(c) == 127 for c in url)):
        raise ValueError("Invalid public data endpoint.")
    try:
        parsed = urlsplit(url)
        endpoint = _ENDPOINTS.get(parsed.netloc)
    except ValueError:
        raise ValueError("Invalid public data endpoint.") from None
    if (parsed.scheme != "https" or endpoint is None or parsed.fragment
            or not endpoint.fullmatch(parsed.path)
            or (parsed.netloc == "apisidra.ibge.gov.br" and parsed.query)):
        raise ValueError("Only the official HTTPS BCB and IBGE data endpoints are supported.")


class _NoRedirect(HTTPRedirectHandler):
    """Do not follow redirects; a changed endpoint requires explicit review."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise DataSourceError("Unexpected redirect from official data service.")


def _reject_constant(value):
    raise ValueError("Non-finite JSON value.")


def _bounded_int(value):
    # Explicit limit on every supported Python, including 3.10.
    if len(value.lstrip("-")) > MAX_NUMBER_TOKEN:
        raise ValueError("JSON integer exceeds supported length.")
    return int(value)


def _bounded_float(value):
    if len(value) > MAX_NUMBER_TOKEN:
        raise ValueError("JSON number exceeds supported length.")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Non-finite JSON number.")
    # Do not silently convert an out-of-range nonzero token to zero.
    mantissa = re.split("[eE]", value, maxsplit=1)[0]
    if number == 0 and any(c in "123456789" for c in mantissa):
        raise ValueError("JSON number underflows supported precision.")
    return number


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate JSON key.")
        out[key] = value
    return out


def get_json(url: str, timeout: float = 30):
    """Fetch bounded JSON without following redirects or exposing raw errors."""
    _validate_url(url)
    if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
            or not 0 < timeout <= 120 or not math.isfinite(timeout)):
        raise ValueError("timeout must be a finite number of seconds in (0, 120].")
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "agrofinbr/0.16.0"})
    # Default HTTPS handlers verify server certificates. Respect the host's
    # normal proxy configuration; no custom credentials are included here.
    opener = build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=timeout) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
        if len(payload) > MAX_RESPONSE_BYTES:
            raise DataSourceError("Response too large; request a smaller period or area.")
        return json.loads(payload, parse_constant=_reject_constant, parse_int=_bounded_int,
                          parse_float=_bounded_float, object_pairs_hook=_unique_pairs)
    except HTTPError as exc:
        raise DataSourceError(f"Official source HTTP {exc.code}; check your query or retry later.") from None
    except (URLError, TimeoutError, OSError, HTTPException, ValueError, RecursionError):
        raise DataSourceError("Unable to read official JSON data; check connectivity and query.") from None
