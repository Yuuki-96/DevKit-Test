import json
import os
import tempfile
import unittest

import helper


class TestJson(unittest.TestCase):
    def test_pretty_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write('{"b":1,"a":[1,2,3]}')
            r = helper.run_devkit("json", p)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(json.loads(r.stdout), {"b": 1, "a": [1, 2, 3]})

    def test_stdin(self):
        r = helper.run_devkit("json", stdin='{"x": 1}')
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), {"x": 1})

    def test_invalid(self):
        r = helper.run_devkit("json", stdin="{not json}")
        self.assertEqual(r.returncode, 1)
        self.assertIn("invalid JSON", r.stderr)

    def test_empty(self):
        r = helper.run_devkit("json", stdin="")
        self.assertEqual(r.returncode, 1)
        self.assertIn("empty", r.stderr)

    def test_nonexistent(self):
        r = helper.run_devkit("json", "no-such-file-xyz.json")
        self.assertEqual(r.returncode, 1)

    def test_unicode_content(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "u.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write('{"name": "h\u00e9llo"}')
            r = helper.run_devkit("json", p)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(json.loads(r.stdout), {"name": "h\u00e9llo"})


if __name__ == "__main__":
    unittest.main()
