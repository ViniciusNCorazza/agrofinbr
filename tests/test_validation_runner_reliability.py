"""Synthetic failure-path tests; no external network or real browser needed."""
import contextlib
import errno
import io
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import inspect_conab_costs as conab
import check_browser_smoke as smoke


class ConabTransportTests(unittest.TestCase):
    URL=conab.BASE+"agricolas/example.xls/@@download/file"

    def response(self, data=b"data"):
        response=MagicMock()
        response.__enter__.return_value=response
        response.geturl.return_value=self.URL
        response.read.return_value=data
        return response

    def test_unreachable_recovers_and_backoff_is_bounded(self):
        failure=URLError(OSError(errno.ENETUNREACH,"network"))
        with patch.object(conab,"urlopen",side_effect=[failure,self.response()]) as fetch, \
             patch.object(conab.time,"sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(conab.get(self.URL,4),b"data")
            self.assertEqual(fetch.call_count,2)
            sleep.assert_called_once_with(1)

    def test_persistent_transient_error_remains_failure(self):
        failure=URLError(socket.gaierror(socket.EAI_AGAIN,"DNS"))
        with patch.object(conab,"urlopen",side_effect=failure) as fetch, \
             patch.object(conab.time,"sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(URLError):
                conab.get(self.URL,4)
            self.assertEqual(fetch.call_count,3)
            self.assertEqual([x.args for x in sleep.call_args_list],[(1,),(2,)])

    def test_access_limits_and_invalid_payload_are_not_retried(self):
        for status,headers in ((403,{}),(404,{}),(429,{}),(503,{"Retry-After":"120"})):
            with self.subTest(status=status), \
                 patch.object(conab,"urlopen",side_effect=HTTPError(self.URL,status,"stop",headers,None)) as fetch, \
                 patch.object(conab.time,"sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(HTTPError):
                    conab.get(self.URL,4)
                fetch.assert_called_once()
                sleep.assert_not_called()
        for data in (b"",b"12345"):
            with patch.object(conab,"urlopen",return_value=self.response(data)) as fetch, \
                 patch.object(conab.time,"sleep") as sleep:
                with self.assertRaises(ValueError):
                    conab.get(self.URL,4)
                fetch.assert_called_once()
                sleep.assert_not_called()

    def test_explicit_gateway_error_can_recover(self):
        with patch.object(conab,"urlopen",side_effect=[HTTPError(self.URL,502,"gateway",{},None),self.response()]) as fetch, \
             patch.object(conab.time,"sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(conab.get(self.URL,4),b"data")
            self.assertEqual(fetch.call_count,2)
            sleep.assert_called_once_with(1)


class BrowserRunnerTests(unittest.TestCase):
    def test_timeout_retries_once_with_fresh_profile(self):
        completed=subprocess.CompletedProcess([],0,"<html>ok</html>","")
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(smoke.subprocess,"run",side_effect=[subprocess.TimeoutExpired("chrome",35),completed]) as run, \
             contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            self.assertIs(smoke.render_page("chrome",Path(directory),"index.html"),completed)
            self.assertEqual(run.call_count,2)
            profiles=[next(x for x in call.args[0] if x.startswith("--user-data-dir=")) for call in run.call_args_list]
            self.assertNotEqual(*profiles)
            self.assertEqual([call.kwargs["timeout"] for call in run.call_args_list],[35,35])

    def test_double_timeout_or_nonzero_exit_does_not_pass(self):
        for error,expected in ((subprocess.TimeoutExpired("chrome",35),2),
                               (subprocess.CalledProcessError(1,"chrome"),1),
                               (OSError(errno.ENOENT,"not found"),1)):
            with self.subTest(error=type(error).__name__), tempfile.TemporaryDirectory() as directory, \
                 patch.object(smoke.subprocess,"run",side_effect=error) as run, \
                 contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(type(error)):
                    smoke.render_page("chrome",Path(directory),"index.html")
                self.assertEqual(run.call_count,expected)


if __name__=="__main__":
    unittest.main()
