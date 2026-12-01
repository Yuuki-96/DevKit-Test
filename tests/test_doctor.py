import unittest

import helper


class TestDoctor(unittest.TestCase):
    def test_sections(self):
        r = helper.run_devkit("doctor")
        self.assertEqual(r.returncode, 0)
        for token in (
            "Python:",
            "Node:",
            "Git:",
            "CWD:",
            "PATH presence",
            "Environment variables",
        ):
            self.assertIn(token, r.stdout)

    def test_secret_values_not_leaked(self):
        env = {
            "SUPER_SECRET_TOKEN": "hunter2-do-not-leak",
            "FOO": "contains-token-value",
            "PLAIN_VAR": "visible-value",
        }
        r = helper.run_devkit("doctor", env=env)
        self.assertEqual(r.returncode, 0)
        for secret in ("hunter2-do-not-leak", "contains-token-value", "visible-value"):
            self.assertNotIn(secret, r.stdout)
        for name in ("SUPER_SECRET_TOKEN", "FOO", "PLAIN_VAR"):
            self.assertIn(name, r.stdout)


if __name__ == "__main__":
    unittest.main()
