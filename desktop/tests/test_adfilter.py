import unittest
from adfilter import is_blocked
class FilterTests(unittest.TestCase):
    def test_blocks_domains_and_subdomains(self):
        for host in ('doubleclick.net','a.doubleclick.net','ADS.GOOGLESYNDICATION.COM.','google-analytics.com'):
            self.assertTrue(is_blocked(host), host)
    def test_preserves_other_domains(self):
        for host in ('example.org','notdoubleclick.net','doubleclick.net.example.org','duckduckgo.com',None):
            self.assertFalse(is_blocked(host), host)
