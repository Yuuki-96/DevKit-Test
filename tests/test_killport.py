import os
import socket
import subprocess
import sys
import unittest

import helper

LISTENER = (
    "import socket, sys, time\n"
    "s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\n"
    "s.bind(('127.0.0.1', 0))\n"
    "s.listen(1)\n"
    "print(s.getsockname()[1], flush=True)\n"
    "time.sleep(120)\n"
)


def _spawn_listener():
    proc = subprocess.Popen(
        [sys.executable, "-c", LISTENER],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    port = int(proc.stdout.readline().strip())
    return proc, port


def _stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate(timeout=10)


class TestKillport(unittest.TestCase):
    def test_dry_run_kills_nothing(self):
        proc, port = _spawn_listener()
        try:
            r = helper.run_devkit("killport", str(port))
            self.assertEqual(r.returncode, 0)
            self.assertIn("Would terminate", r.stdout)
            self.assertIn(str(proc.pid), r.stdout)
            self.assertIsNone(proc.poll(), "dry run must not kill the process")
        finally:
            _stop(proc)

    def test_kill_yes_terminates_single_pid(self):
        proc, port = _spawn_listener()
        try:
            r = helper.run_devkit("killport", str(port), "--yes")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Terminated", r.stdout)
            self.assertEqual(proc.wait(timeout=10), 1)
            proc.stdout.close()
            proc.stderr.close()
        finally:
            if proc.poll() is None:
                _stop(proc)

    def test_free_port_exit_1(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        r = helper.run_devkit("killport", str(port))
        self.assertEqual(r.returncode, 1)
        self.assertIn("no process listening", r.stderr)

    def test_refuse_system_pid(self):
        from devkit import commands

        for pid in (0, 4):
            self.assertIn("protected", commands._refusal_reason(pid, "?"))

    def test_refuse_own_pid(self):
        from devkit import commands

        self.assertIn("itself", commands._refusal_reason(os.getpid(), sys.executable))

    def test_refuse_parent_pid(self):
        from devkit import commands

        self.assertIn("parent", commands._refusal_reason(os.getppid(), sys.executable))

    def test_refuse_windows_image(self):
        from devkit import commands

        reason = commands._refusal_reason(9999, r"C:\Windows\System32\notepad.exe")
        self.assertIn("C:\\Windows", reason)

    def test_refuse_unresolvable_image(self):
        from devkit import commands

        self.assertIn("cannot resolve", commands._refusal_reason(9999, "?"))


if __name__ == "__main__":
    unittest.main()
