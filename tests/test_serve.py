import os
import socket
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request

import helper


def _start_serve(directory, *extra):
    return subprocess.Popen(
        [sys.executable, "-m", "devkit", "serve", directory, *extra],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=helper.ROOT,
    )


def _stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate(timeout=10)


class TestServe(unittest.TestCase):
    def test_serve_ephemeral_and_fetch(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "hello.txt"), "w", encoding="utf-8") as f:
                f.write("hello devkit")
            proc = _start_serve(d, "--port", "0")
            self.addCleanup(_stop, proc)
            port_line = proc.stdout.readline().strip()
            self.assertTrue(port_line.isdigit(), "no port reported: {0!r}".format(port_line))
            port = int(port_line)
            with urllib.request.urlopen(
                "http://127.0.0.1:{0}/hello.txt".format(port), timeout=5
            ) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.read().decode("utf-8"), "hello devkit")

    def test_serve_no_traversal(self):
        with tempfile.TemporaryDirectory() as root:
            served = os.path.join(root, "www")
            os.mkdir(served)
            with open(os.path.join(served, "ok.txt"), "w", encoding="utf-8") as f:
                f.write("inside")
            with open(os.path.join(root, "secret.txt"), "w", encoding="utf-8") as f:
                f.write("SECRET")
            proc = _start_serve(served, "--port", "0")
            self.addCleanup(_stop, proc)
            port = int(proc.stdout.readline().strip())
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(
                    "http://127.0.0.1:{0}/%2e%2e/secret.txt".format(port), timeout=5
                )
            self.assertEqual(ctx.exception.code, 404)
            ctx.exception.close()

    def test_serve_occupied_port_fails(self):
        holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        holder.bind(("127.0.0.1", 0))
        holder.listen(1)
        self.addCleanup(holder.close)
        port = holder.getsockname()[1]
        with tempfile.TemporaryDirectory() as d:
            r = helper.run_devkit("serve", d, "--port", str(port))
        self.assertEqual(r.returncode, 1)
        self.assertIn("could not bind", r.stderr)

    def test_serve_nonexistent_dir(self):
        r = helper.run_devkit("serve", "definitely-not-a-dir-xyz", "--port", "0")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not a directory", r.stderr)

    def test_serve_ctrl_c_exits_0(self):
        import contextlib
        import io

        from devkit import commands

        class FakeServer:
            def __init__(self, addr, handler):
                self.server_address = addr

            def serve_forever(self):
                raise KeyboardInterrupt

            def server_close(self):
                pass

        original = commands.ReuseDisabledHTTPServer
        commands.ReuseDisabledHTTPServer = FakeServer
        self.addCleanup(setattr, commands, "ReuseDisabledHTTPServer", original)

        class Args:
            dir = tempfile.gettempdir()
            port = 0

        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
            io.StringIO()
        ):
            self.assertEqual(commands.cmd_serve(Args()), 0)


if __name__ == "__main__":
    unittest.main()
