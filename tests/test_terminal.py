import os
import unittest

from devkit import terminal


class FakeStream:
    def __init__(self, isatty_result):
        self._isatty = isatty_result

    def isatty(self):
        return self._isatty


class TestTerminal(unittest.TestCase):
    def setUp(self):
        self._had = os.environ.pop("NO_COLOR", None)

    def tearDown(self):
        if self._had is not None:
            os.environ["NO_COLOR"] = self._had

    def test_no_tty_no_color(self):
        self.assertFalse(terminal.enabled(FakeStream(False)))
        self.assertEqual(terminal.style("x", "red", FakeStream(False)), "x")

    def test_tty_color(self):
        self.assertTrue(terminal.enabled(FakeStream(True)))
        self.assertIn("\x1b[31m", terminal.style("x", "red", FakeStream(True)))

    def test_no_color_env(self):
        os.environ["NO_COLOR"] = "1"
        self.assertFalse(terminal.enabled(FakeStream(True)))
        self.assertEqual(terminal.style("x", "red", FakeStream(True)), "x")

    def test_unknown_style_no_color(self):
        self.assertEqual(terminal.style("x", "nope", FakeStream(True)), "x")


if __name__ == "__main__":
    unittest.main()
