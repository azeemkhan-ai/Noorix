import importlib.util
import os
import pathlib
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock
import urllib.error


APP_PATH = pathlib.Path(__file__).parents[1] / "config/includes.chroot/usr/bin/noor-assistant"
SPEC = importlib.util.spec_from_loader(
    "noor_assistant", SourceFileLoader("noor_assistant", str(APP_PATH))
)
noor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(noor)


class NoorActionTests(unittest.TestCase):
    def test_file_search_is_limited_to_home_and_matches_names(self):
        with tempfile.TemporaryDirectory() as home:
            pathlib.Path(home, "report.txt").touch()
            pathlib.Path(home, "other.txt").touch()
            with mock.patch.dict(os.environ, {"HOME": home}):
                result = noor.find_files("REPORT")
        self.assertIn("report.txt", result)
        self.assertNotIn("other.txt", result)

    def test_open_app_uses_only_fixed_executable_without_shell(self):
        with mock.patch.object(noor.shutil, "which", return_value="/usr/bin/firefox-esr"), \
             mock.patch.object(noor.subprocess, "Popen") as popen:
            result = noor.open_application("Firefox")
        self.assertEqual(result, "Opened Firefox.")
        self.assertEqual(popen.call_args.args[0], ["/usr/bin/firefox-esr"])
        self.assertFalse(popen.call_args.kwargs.get("shell", False))

    def test_unlisted_app_is_not_started(self):
        with mock.patch.object(noor.subprocess, "Popen") as popen:
            result = noor.open_application("sh")
        self.assertIn("not on Noor's allow-list", result)
        popen.assert_not_called()

    def test_unknown_commands_do_not_reach_the_model_dispatch(self):
        self.assertIn("Unknown Noor command", noor.local_action("/run rm -rf /"))

    def test_chat_reports_offline_model_without_breaking_local_actions(self):
        with mock.patch.object(
            noor.urllib.request, "urlopen", side_effect=urllib.error.URLError("offline")
        ):
            answer, updated_history = noor.ask_model([], "hello")
        self.assertIn("not ready", answer)
        self.assertIsNone(updated_history)
        self.assertIn("System status", noor.local_action("/status"))


if __name__ == "__main__":
    unittest.main()
