"""Small HTTP client with explicit timeouts and bounded responses."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

class DataSourceError(RuntimeError):
    """An official service returned an error or an unexpected payload."""

def get_json(url: str, timeout: float = 30):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "agrofinbr/0.5.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = response.read(20_000_001)
        if len(payload) > 20_000_000:
            raise DataSourceError("Response too large; request a smaller period or area.")
        return json.loads(payload)
    except HTTPError as exc:
        raise DataSourceError(f"Official source HTTP {exc.code}; check your query or retry later.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise DataSourceError(f"Unable to read official data: {exc}") from exc
