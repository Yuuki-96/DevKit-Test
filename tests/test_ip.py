import ipaddress
import unittest

import helper


class TestIp(unittest.TestCase):
    def test_ip_prints_addresses(self):
        r = helper.run_devkit("ip")
        self.assertEqual(r.returncode, 0)
        lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        self.assertTrue(lines, "no addresses printed")
        for line in lines:
            ipaddress.ip_address(line.split("%")[0])


if __name__ == "__main__":
    unittest.main()
