import hashlib
import os
import tempfile
import unittest

import helper


class TestHash(unittest.TestCase):
    def test_sha256_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "file.txt")
            data = b"hello devkit\n"
            with open(p, "wb") as f:
                f.write(data)
            r = helper.run_devkit("hash", p)
            self.assertEqual(r.returncode, 0)
            expected = hashlib.sha256(data).hexdigest()
            self.assertEqual(r.stdout.strip(), "sha256  {0}  {1}".format(expected, p))

    def test_md5_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "file.bin")
            data = b"abc123"
            with open(p, "wb") as f:
                f.write(data)
            r = helper.run_devkit("hash", p, "--algo", "md5")
            self.assertEqual(r.returncode, 0)
            expected = hashlib.md5(data, usedforsecurity=False).hexdigest()
            self.assertEqual(r.stdout.strip(), "md5  {0}  {1}".format(expected, p))

    def test_stdin(self):
        r = helper.run_devkit("hash", "-", stdin="hello world")
        self.assertEqual(r.returncode, 0)
        expected = hashlib.sha256(b"hello world").hexdigest()
        self.assertEqual(r.stdout.strip(), "sha256  {0}  stdin".format(expected))

    def test_empty_stdin(self):
        r = helper.run_devkit("hash", "-", stdin="")
        self.assertEqual(r.returncode, 1)
        self.assertIn("empty stdin", r.stderr)

    def test_directory(self):
        with tempfile.TemporaryDirectory() as d:
            r = helper.run_devkit("hash", d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("directory", r.stderr)

    def test_nonexistent(self):
        r = helper.run_devkit("hash", "no-such-file-xyz")
        self.assertEqual(r.returncode, 1)

    def test_path_with_space(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(d, "dir with space")
            os.mkdir(sub)
            p = os.path.join(sub, "my file.txt")
            data = b"space"
            with open(p, "wb") as f:
                f.write(data)
            r = helper.run_devkit("hash", p)
            self.assertEqual(r.returncode, 0)
            self.assertIn(
                "sha256  {0}".format(hashlib.sha256(data).hexdigest()), r.stdout
            )

    def test_unicode_path(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "fichier-\u00e9.txt")
            data = "h\u00e9llo w\u00f6rld".encode("utf-8")
            with open(p, "wb") as f:
                f.write(data)
            r = helper.run_devkit("hash", p)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(
                r.stdout.strip(),
                "sha256  {0}  {1}".format(hashlib.sha256(data).hexdigest(), p),
            )


if __name__ == "__main__":
    unittest.main()
