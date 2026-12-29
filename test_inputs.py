"""CLI input selection without real preservation packages or media tools."""

import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pbcorethat


class InputTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.folder = root / "batch one"
        self.folder.mkdir()
        self.csv = root / "inventory export.csv"
        # A non-AV record is skipped, so no media processing is needed.
        self.csv.write_text("obj_object_identifier,obj_media_type\nx1,text\n",
                            encoding="utf-8")

    def run_cli(self, args, answers, interactive=True):
        with patch("sys.stdin.isatty", return_value=interactive), \
                patch("builtins.input", side_effect=answers) as prompt, \
                patch.object(pbcorethat, "log", autospec=True) as log, \
                patch.object(pbcorethat, "Prober"), redirect_stderr(StringIO()):
            status = pbcorethat.main(["--dry-run", *args])
            self.assertEqual(prompt.call_count, len(answers))
            return status, log

    def test_prompts_for_both_paths(self):
        _, log = self.run_cli([], [str(self.folder), str(self.csv)])
        log.info.assert_any_call("Inventory: %s", self.csv.name)

    def test_discovers_csv_after_directory_prompt(self):
        self.csv.rename(self.folder / self.csv.name)
        _, log = self.run_cli([], [str(self.folder)])
        log.info.assert_any_call("Inventory: %s", self.csv.name)

    def test_explicit_csv_is_not_replaced(self):
        status, _ = self.run_cli([str(self.folder), "--csv", "missing.csv"], [])
        self.assertEqual(status, 1)

    def test_non_interactive_input_never_prompts(self):
        with self.assertRaises(SystemExit) as exc:
            self.run_cli([], [], interactive=False)
        self.assertEqual(exc.exception.code, 2)
        status, _ = self.run_cli([str(self.folder)], [], interactive=False)
        self.assertEqual(status, 1)

    def test_blank_or_eof_is_not_the_current_directory(self):
        for reply in ("   ", EOFError()):
            with self.subTest(reply=reply):
                status, _ = self.run_cli([], [reply])
                self.assertEqual(status, 1)
