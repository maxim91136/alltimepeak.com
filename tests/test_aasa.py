"""Universal Links: the apple-app-site-association file lists only the shared paths and is served as JSON."""
import json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class AasaTest(unittest.TestCase):
    def test_file_and_paths(self):
        d = json.load(open(os.path.join(ROOT, "site/.well-known/apple-app-site-association"), encoding="utf-8"))
        det = d["applinks"]["details"]
        self.assertEqual(len(det), 1)
        self.assertEqual(det[0]["appIDs"], ["7B2XW298Y6.com.dreierlabs.alltimepeak"])
        self.assertEqual([c["/"] for c in det[0]["components"]], ["/", "/sport/", "/economy/"])  # not the whole site

    def test_served_as_json_without_redirect(self):
        h = open(os.path.join(ROOT, "site/_headers"), encoding="utf-8").read()
        self.assertRegex(h, r"/\.well-known/apple-app-site-association\n  Content-Type: application/json")
        self.assertNotIn("apple-app-site-association", open(os.path.join(ROOT, "site/_redirects"), encoding="utf-8").read())

    def test_generator_writes_it(self):
        s = open(os.path.join(ROOT, "scripts/build_site.py"), encoding="utf-8").read()
        self.assertIn('write(AASA)', s)
        self.assertIn("/.well-known/apple-app-site-association\n  Content-Type: application/json", s)
