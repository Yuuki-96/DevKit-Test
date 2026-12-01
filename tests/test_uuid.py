import re
import unittest

import helper

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


class TestUuid(unittest.TestCase):
    def test_default_one(self):
        r = helper.run_devkit("uuid")
        self.assertEqual(r.returncode, 0)
        lines = r.stdout.splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(UUID_RE.match(lines[0]), lines[0])

    def test_count(self):
        r = helper.run_devkit("uuid", "-n", "5")
        self.assertEqual(r.returncode, 0)
        lines = r.stdout.splitlines()
        self.assertEqual(len(lines), 5)
        self.assertEqual(len(set(lines)), 5, "UUIDs must be unique")
        for line in lines:
            self.assertTrue(UUID_RE.match(line), line)

    def test_n_zero_exit_2(self):
        r = helper.run_devkit("uuid", "-n", "0")
        self.assertEqual(r.returncode, 2)
        self.assertIn("-n", r.stderr)

    def test_n_negative_exit_2(self):
        r = helper.run_devkit("uuid", "-n", "-3")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
