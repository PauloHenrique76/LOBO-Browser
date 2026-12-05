import unittest
import json
from update_center import newer_release
class UpdateTests(unittest.TestCase):
    def test_newest_and_no_draft(self):
        rows=[{'tag_name':'v2.10-alpha','draft':False},{'tag_name':'v99.0','draft':True},{'tag_name':'v2.3-alpha','draft':False}]
        self.assertEqual(newer_release(json.dumps(rows),'2.2-alpha'),'v2.10-alpha')
    def test_no_downgrade(self):
        self.assertIsNone(newer_release(json.dumps([{'tag_name':'v2.1-alpha','draft':False}]),'2.2-alpha'))
    def test_ignore_bad_tag(self):
        self.assertIsNone(newer_release(json.dumps([{'tag_name':'https://evil.example','draft':False}]),'2.2-alpha'))
    def test_stable_after_alpha(self):
        self.assertEqual(newer_release('[{"tag_name":"v2.2","draft":false}]','2.2-alpha'),'v2.2')
