import unittest

import helper


class TestTopLevel(unittest.TestCase):
    def test_version(self):
        r = helper.run_devkit("--version")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "devkit 0.1.0")

    def test_help(self):
        r = helper.run_devkit("--help")
        self.assertEqual(r.returncode, 0)
        self.assertIn("usage:", r.stdout.lower())

    def test_no_args_exit_2(self):
        r = helper.run_devkit()
        self.assertEqual(r.returncode, 2)

    def test_unknown_flag_exit_2(self):
        r = helper.run_devkit("--bogus")
        self.assertEqual(r.returncode, 2)

    def test_unknown_subcommand_exit_2(self):
        r = helper.run_devkit("nonesuch")
        self.assertEqual(r.returncode, 2)

    def test_subcommand_help(self):
        for cmd in ("ports", "killport", "serve", "hash", "json", "uuid", "ip", "doctor"):
            with self.subTest(cmd=cmd):
                r = helper.run_devkit(cmd, "--help")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("usage:", r.stdout.lower())


if __name__ == "__main__":
    unittest.main()
