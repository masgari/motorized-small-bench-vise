"""Checks for tool/edit.py. Run: python3 -m unittest tool/edit_test.py"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit  # noqa: E402


def call(*argv, stdin=None):
    out, err = io.StringIO(), io.StringIO()
    old_stdin = sys.stdin
    if stdin is not None:
        sys.stdin = io.StringIO(stdin)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = edit.main(list(argv))
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue(), err.getvalue()


class EditTool(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        os.environ["EDIT_STASH_DIR"] = os.path.join(self.dir.name, "stash")
        self.path = os.path.join(self.dir.name, "a.txt")
        self.write("one\ntwo\ntwo\nthree\n")

    def write(self, text, path=None):
        with open(path or self.path, "w", newline="") as handle:
            handle.write(text)

    def text(self, path=None):
        with open(path or self.path, newline="") as handle:
            return handle.read()

    def test_replaces_one_match(self):
        code, out, _ = call("replace", self.path, "--old", "one", "--new", "1")
        self.assertEqual(code, 0)
        self.assertEqual(self.text(), "1\ntwo\ntwo\nthree\n")
        self.assertIn("line 1", out)

    def test_refuses_when_text_is_missing_and_leaves_file_alone(self):
        code, _, err = call("replace", self.path, "--old", "nope", "--new", "x")
        self.assertEqual(code, 1)
        self.assertIn("found 0", err)
        self.assertEqual(self.text(), "one\ntwo\ntwo\nthree\n")

    def test_refuses_an_ambiguous_match_and_names_the_lines(self):
        code, _, err = call("replace", self.path, "--old", "two", "--new", "2")
        self.assertEqual(code, 1)
        self.assertIn("lines [2, 3]", err)

    def test_all_replaces_every_match(self):
        code, _, _ = call("replace", self.path, "--old", "two", "--new", "2", "--all")
        self.assertEqual(code, 0)
        self.assertEqual(self.text(), "one\n2\n2\nthree\n")

    def test_within_limits_the_search(self):
        self.write("a x\n## T\nx\n## U\nx\n")
        code, _, _ = call("replace", self.path, "--old", "x", "--new", "y", "--within", "## T", "## U")
        self.assertEqual(code, 0)
        self.assertEqual(self.text(), "a x\n## T\ny\n## U\nx\n")

    def test_section_replaces_up_to_the_next_marker(self):
        self.write("# A\nold\n# B\nkeep\n")
        code, _, _ = call("section", self.path, "--start", "# A", "--end", "# B", "--new", "# A\nnew\n")
        self.assertEqual(code, 0)
        self.assertEqual(self.text(), "# A\nnew\n# B\nkeep\n")

    def test_apply_is_all_or_nothing_across_files(self):
        other = os.path.join(self.dir.name, "b.txt")
        self.write("alpha\n", other)
        spec = json.dumps([
            {"file": self.path, "old": "one", "new": "1"},
            {"file": other, "old": "missing", "new": "x"},
        ])
        code, _, err = call("apply", stdin=spec)
        self.assertEqual(code, 1)
        self.assertIn("b.txt", err)
        self.assertEqual(self.text(), "one\ntwo\ntwo\nthree\n", "first edit must not be written")

    def test_later_edits_see_earlier_ones(self):
        spec = json.dumps([
            {"file": self.path, "old": "one", "new": "uno"},
            {"file": self.path, "old": "uno", "new": "eins"},
        ])
        self.assertEqual(call("apply", stdin=spec)[0], 0)
        self.assertTrue(self.text().startswith("eins\n"))

    def test_dry_run_shows_a_diff_and_writes_nothing(self):
        code, out, _ = call("replace", self.path, "--old", "one", "--new", "1", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("-one", out)
        self.assertEqual(self.text(), "one\ntwo\ntwo\nthree\n")

    def test_keeps_windows_line_endings(self):
        self.write("one\r\ntwo\r\n")
        call("replace", self.path, "--old", "one", "--new", "1")
        self.assertEqual(self.text(), "1\r\ntwo\r\n")

    def test_stash_then_restore_brings_back_the_original(self):
        self.assertEqual(call("stash", self.path)[0], 0)
        call("replace", self.path, "--old", "one", "--new", "changed")
        self.assertEqual(call("restore", self.path)[0], 0)
        self.assertEqual(self.text(), "one\ntwo\ntwo\nthree\n")

    def test_stash_will_not_overwrite_a_copy_unless_forced(self):
        call("stash", self.path)
        call("replace", self.path, "--old", "one", "--new", "changed")
        code, _, err = call("stash", self.path)
        self.assertEqual(code, 1)
        self.assertIn("already stashed", err)
        self.assertEqual(call("restore", self.path)[0], 0)
        self.assertTrue(self.text().startswith("one\n"), "the good copy survived")

    def test_restore_without_a_stash_is_refused(self):
        self.assertEqual(call("restore", self.path)[0], 1)


if __name__ == "__main__":
    unittest.main()
