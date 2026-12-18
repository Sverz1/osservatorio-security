"""Verifiche offline del formato usato dall'interfaccia e dal workflow."""
import unittest
from unittest.mock import patch

import build_data as build


class LinkTests(unittest.TestCase):
    def test_http_policy(self):
        for code in (200, 206, 301, 308, 401, 403, 405, 429):
            self.assertTrue(build.valid_status(code))
        for code in (0, 400, 404, 410, 500, 503):
            self.assertFalse(build.valid_status(code))
        for url in ("file:///tmp/test", "https://", "http://127.0.0.1/", "http://[::1]/"):
            self.assertFalse(build.public_url(url))

    def test_reference_kinds(self):
        base = "https://example.org/"
        for path, tags, name, kind in [
            ("fix", ["patch"], "", "patch"),
            ("changes/commit/abc", [], "", "patch"),
            ("releases/tag/v1", [], "", "patch"),
            ("fix", ["patch"], "Emergency patch", "hotfix"),
            ("updates/hotfix-2", [], "", "hotfix"),
            ("information", ["vendor-advisory"], "", "advisory"),
            ("update-guide/1", [], "", "advisory"),
            ("support/article/1", [], "", "advisory"),
            ("security-advisory", [], "", "advisory"),
        ]:
            with self.subTest(path=path):
                ref = build.classify_fix({"url": base + path, "tags": tags, "name": name})
                self.assertEqual(ref, {"label": kind.capitalize(), "url": base + path, "kind": kind})
        self.assertIsNone(build.classify_fix({"url": base + "news"}))
        self.assertIsNone(build.classify_fix({"url": build.NVD + "CVE-2000-0001", "tags": ["patch"]}))

    def test_product_is_unambiguous(self):
        apps = [{"vendor": "Acme", "product": "Editor"}]
        self.assertEqual(build.affected_product({"affected": apps}), "Editor")
        apps.append({"vendor": "Acme", "product": "Viewer"})
        self.assertEqual(build.affected_product({"affected": apps}), "Acme")
        apps.append({"vendor": "Other", "product": "Viewer"})
        self.assertIsNone(build.affected_product({"affected": apps}))
        self.assertIsNone(build.affected_product({"affected": [{"product": "n/a"}]}))

    def test_missing_score_and_duplicate_links(self):
        cve = "CVE-2000-0001"
        source = "https://example.org/article"
        fix = "https://example.org/hotfix"
        dead = "https://example.org/patch"
        refs = [{"url": url, "tags": ["vendor-advisory"]} for url in
                (source.replace("https:", "http:"), fix, dead, build.NVD + cve)]
        items = [{"url": source, "cve": [cve], "refs": refs}]
        with patch.object(build, "fetch", return_value='{"containers":{"cna":{"references":[{"url":"https://example.org/hotfix"}]}}}'):
            cves = build.enrich_severity(items)
        self.assertIsNone(cves[cve]["score"])
        items[0]["fixes"].extend(filter(None, map(build.classify_fix, refs)))
        with patch.object(build, "check_links", side_effect=lambda urls: urls - {dead}):
            build.verify_items(items, cves, True)
        self.assertEqual(items[0]["refs"], [])
        self.assertEqual(items[0]["fixes"], [{"label": "Hotfix", "kind": "hotfix", "url": fix}])

    def test_multi_product_fixes(self):
        codes = ["CVE-2000-0001", "CVE-2000-0002"]
        items = [{"url": "https://example.org/news", "cve": codes, "refs": []}]
        entries = {code: {"score": None, "severity": "unknown", "product": product,
                          "fixes": [{"kind": "patch", "label": "Patch", "url": "https://example.org/"+product}]}
                   for code, product in zip(codes, ["One", "Two"])}
        with patch.object(build, "fetch_cve_severity", return_value=entries):
            cves = build.enrich_severity(items)
        with patch.object(build, "check_links", side_effect=lambda urls: urls):
            build.verify_items(items, cves, True)
        self.assertEqual([f["product"] for f in items[0]["fixes"]], ["One", "Two"])

    def test_unavailable_link(self):
        cve = "CVE-2000-0001"
        url = "https://example.org/news"
        items = [{"url": url, "cve": [cve], "refs": [], "fixes": []}]
        cves = {cve: {"url": build.NVD + cve}}
        with patch.object(build, "fetch_poc_map", return_value={cve: [{"url": url + "/gone"}]}), \
             patch.object(build, "check_links", return_value={url}):
            build.verify_items(items, cves, False)
        self.assertNotIn("url", cves[cve])
        self.assertEqual(items[0]["poc"], {"available": False})


if __name__ == "__main__":
    unittest.main()
