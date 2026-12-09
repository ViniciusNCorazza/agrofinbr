import unittest
from io import BytesIO
from http.client import IncompleteRead, BadStatusLine
from unittest.mock import patch, Mock
from urllib.error import URLError, HTTPError
from urllib.request import Request
from agrofinbr.http import get_json, _NoRedirect, MAX_RESPONSE_BYTES
from agrofinbr import DataSourceError

BCB = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json"
IBGE = "https://apisidra.ibge.gov.br/values/t/1612/n1/all/v/all/p/2024/c81/all"


class HTTPTests(unittest.TestCase):
    @patch("agrofinbr.http.build_opener")
    def test_official_endpoints(self, build):
        for url in (BCB, IBGE):
            build.return_value.open.return_value = BytesIO(b'[{"valor":"1"}]')
            self.assertEqual(get_json(url), [{"valor": "1"}])
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, url)
            self.assertEqual(build.return_value.open.call_args.kwargs["timeout"], 30)
            self.assertIsInstance(build.call_args.args[0], _NoRedirect)

    @patch("agrofinbr.http.build_opener")
    def test_disallowed_endpoints(self, build):
        for url in ("http://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados",
                    "https://api.bcb.gov.br.example.org/dados/serie/bcdata.sgs.1/dados",
                    "https://user@api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados",
                    "https://api.bcb.gov.br:443/dados/serie/bcdata.sgs.1/dados",
                    "https://api.bcb.gov.br/other", "https://127.0.0.1/",
                    "file:///etc/passwd", IBGE + "?x=1", IBGE + "#fragment",
                    IBGE + "/../other", IBGE + "\n", IBGE + "/%2e%2e",
                    IBGE + "/" + "a" * 4096):
            with self.subTest(url_type=url.split(":")[0]), self.assertRaises(ValueError):
                get_json(url)
        build.assert_not_called()

    @patch("agrofinbr.http.build_opener")
    def test_timeout_validation(self, build):
        for value in (0, -1, True, float("nan"), float("inf"), 121, "30"):
            with self.subTest(timeout=value), self.assertRaises(ValueError):
                get_json(BCB, value)
        build.assert_not_called()

    def test_redirect_rejected(self):
        with self.assertRaises(DataSourceError):
            _NoRedirect().redirect_request(Request(BCB), None, 302, "Found", {}, IBGE)

    @patch("agrofinbr.http.build_opener")
    def test_read_limit(self, build):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b"x" * (MAX_RESPONSE_BYTES + 1)
        build.return_value.open.return_value = response
        with self.assertRaisesRegex(DataSourceError, "too large"):
            get_json(BCB)
        response.read.assert_called_once_with(MAX_RESPONSE_BYTES + 1)

    @patch("agrofinbr.http.build_opener")
    def test_invalid_json(self, build):
        for payload in (b"<html>", b"\xff", b"[NaN]", b"[Infinity]"):
            build.return_value.open.return_value = BytesIO(payload)
            with self.assertRaises(DataSourceError):
                get_json(BCB)

    @patch("agrofinbr.http.build_opener")
    def test_numeric_json_tokens_and_truncated_responses(self, build):
        for payload in (b'[1e309]', b'[-1e309]', b'[1e-1000]',
                        b'[-1e-1000]', b'['+b'9'*257+b']',
                        b'[0.'+b'1'*257+b']'):
            build.return_value.open.return_value = BytesIO(payload)
            with self.subTest(size=len(payload)), self.assertRaises(DataSourceError):
                get_json(BCB)
        build.return_value.open.return_value = BytesIO(b'[0, -0.0, 0e-1000, 2.5, 123]')
        self.assertEqual(get_json(BCB), [0, 0, 0, 2.5, 123])
        for exc in (IncompleteRead(b"private diagnostic", 100),
                    BadStatusLine("private diagnostic")):
            build.return_value.open.side_effect = exc
            with self.assertRaises(DataSourceError) as cm:
                get_json(BCB)
            self.assertNotIn("private diagnostic", str(cm.exception))

    @patch("agrofinbr.http.build_opener")
    def test_sanitized_errors(self, build):
        for exc in (URLError("private diagnostic"), OSError("private diagnostic"),
                    TimeoutError("private diagnostic")):
            build.return_value.open.side_effect = exc
            with self.assertRaises(DataSourceError) as cm:
                get_json(BCB)
            self.assertNotIn("private diagnostic", str(cm.exception))
        build.return_value.open.side_effect = HTTPError(BCB, 503, "private diagnostic", {}, None)
        with self.assertRaisesRegex(DataSourceError, "HTTP 503") as cm:
            get_json(BCB)
        self.assertNotIn("private diagnostic", str(cm.exception))
