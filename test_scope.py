import ipaddress
import unittest

from main import IPInspector


class ScopeTest(unittest.TestCase):
    def analyze(self, address):
        return IPInspector._analyze_ip(None, ipaddress.ip_address(address))

    def test_scope(self):
        for address, expected in [
            ("10.1.2.3", "Private"), ("8.8.8.8", "Public"),
            ("100.63.255.255", "Public"), ("100.64.0.0", "Shared"),
            ("100.127.255.255", "Shared"), ("100.128.0.0", "Public"),
            ("224.0.0.1", "Multicast"), ("ff02::1", "Multicast"),
            ("127.0.0.1", "Loopback"), ("::1", "Loopback"),
            ("::", "Unspecified"), ("0.0.0.0", "Unspecified"),
            ("fe80::a", "Link-Local"), ("fd00::1234", "Private"),
            ("::ffff:100.64.0.1", "Shared"), ("192.0.2.1", "Special"),
        ]:
            with self.subTest(address=address):
                info = self.analyze(address)
                self.assertEqual(info["scope"], expected)
                if expected != "Public":
                    self.assertNotIn("Global", info["categories"])

    def test_unique_local_note(self):
        self.assertIn("ULA", self.analyze("fc03::1")["notes"])
        for address in ["::1", "fe80::1", "2001:db8::1"]:
            self.assertNotIn("ULA", self.analyze(address)["notes"])
