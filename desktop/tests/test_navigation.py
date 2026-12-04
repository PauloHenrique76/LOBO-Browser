import unittest
from navigation import resolve_input
class NavigationTests(unittest.TestCase):
    def test_search(self): self.assertEqual(resolve_input('segurança digital'), 'https://duckduckgo.com/?q=seguran%C3%A7a+digital')
    def test_domain(self): self.assertEqual(resolve_input('facebook.com'), 'https://facebook.com')
    def test_https(self): self.assertEqual(resolve_input('https://example.com/a?b=1'), 'https://example.com/a?b=1')
    def test_http(self):
        for s in ['http://example.com', 'HTTP://example.com', 'http://localhost:8080']:
            with self.subTest(s=s), self.assertRaises(ValueError): resolve_input(s)
    def test_local(self): self.assertEqual(resolve_input('localhost:8080'), 'https://localhost:8080')
    def test_ipv6(self): self.assertEqual(resolve_input('[::1]:8080'), 'https://[::1]:8080')
    def test_blank(self): self.assertEqual(resolve_input('   '), '')
    def test_nonweb(self):
        for s in ['javascript:alert(1)', 'file:///etc/passwd', 'data:text/html,hi', 'ftp://example.com']:
            with self.subTest(s=s), self.assertRaises(ValueError): resolve_input(s)
    def test_bad_urls(self):
        for s in ['https://', 'https://user:pass@example.com', 'https://example.com:99999', 'https://example.com\\@evil.com', 'https://example.com\nfoo']:
            with self.subTest(s=s), self.assertRaises(ValueError): resolve_input(s)
if __name__ == '__main__': unittest.main()
