import socket
import unittest

import helper


class TestPorts(unittest.TestCase):
    def test_ports_header_and_shape(self):
        r = helper.run_devkit("ports")
        self.assertEqual(r.returncode, 0)
        lines = r.stdout.splitlines()
        self.assertTrue(lines, "ports printed no output")
        self.assertEqual(lines[0], "PORT  PID  IMAGE")
        for line in lines[1:]:
            parts = line.split("  ")
            self.assertEqual(len(parts), 3, "bad row: {0!r}".format(line))
            self.assertTrue(parts[0].isdigit(), "non-numeric port: {0!r}".format(line))
            self.assertTrue(parts[1].isdigit(), "non-numeric PID: {0!r}".format(line))
            self.assertTrue(parts[2], "empty image: {0!r}".format(line))

    def test_ports_sees_listener(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        self.addCleanup(s.close)
        port = s.getsockname()[1]
        r = helper.run_devkit("ports")
        self.assertEqual(r.returncode, 0)
        found = any(
            line.startswith("{0}  ".format(port)) for line in r.stdout.splitlines()[1:]
        )
        self.assertTrue(found, "listener on {0} not reported:\n{1}".format(port, r.stdout))


if __name__ == "__main__":
    unittest.main()
