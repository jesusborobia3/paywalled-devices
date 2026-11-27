import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pdlib  # noqa: E402


def good():
    return {
        "id": "acme-thing", "device": "Thing", "maker": "Acme", "category": "other",
        "lock_type": "subscription", "locked_feature": "Everything",
        "price": "$5/month", "since": "2025-06", "notes": None,
        "alternatives": [{"name": "Libre", "url": "https://example.org", "status": "full"}],
        "sources": ["https://example.com/a", "https://example.net/b"], "verified": True,
    }


class ValidateTests(unittest.TestCase):
    def test_good_entry_has_no_errors(self):
        self.assertEqual(pdlib.validate_entry(good(), "acme-thing.json"), [])

    def test_missing_field(self):
        e = good(); del e["sources"]
        self.assertTrue(any("sources" in x for x in pdlib.validate_entry(e)))

    def test_needs_a_source(self):
        e = good(); e["sources"] = []
        self.assertIn("at least one source is required", pdlib.validate_entry(e))

    def test_http_source_rejected(self):
        e = good(); e["sources"] = ["http://example.com"]
        self.assertTrue(pdlib.validate_entry(e))

    def test_bad_category_and_lock_type(self):
        e = good(); e["category"] = "toaster"; e["lock_type"] = "meh"
        self.assertEqual(len(pdlib.validate_entry(e)), 2)

    def test_filename_must_match_id(self):
        self.assertIn("file name must match id", pdlib.validate_entry(good(), "other.json"))

    def test_bad_since(self):
        e = good(); e["since"] = "June 2025"
        self.assertTrue(pdlib.validate_entry(e))

    def test_unknown_field(self):
        e = good(); e["foo"] = 1
        self.assertTrue(pdlib.validate_entry(e))

    def test_alt_status(self):
        e = good(); e["alternatives"][0]["status"] = "maybe"
        self.assertTrue(pdlib.validate_entry(e))


class LoadAndRenderTests(unittest.TestCase):
    def test_duplicate_id_detected(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("acme-thing.json", "acme-thing-copy.json"):
                Path(d, name).write_text(json.dumps(good()))
            with self.assertRaises(ValueError) as cm:
                pdlib.load_entries(d)
            self.assertIn("duplicate id", str(cm.exception))

    def test_render_escapes_html(self):
        e = good(); e["device"] = "<script>x</script>"
        html = pdlib.render_card(e)
        self.assertNotIn("<script>x", html)
        self.assertIn("&lt;script&gt;", html)

    def test_render_page_fills_placeholders(self):
        out = pdlib.render_page([good()], "{{COUNT}}|{{OPTIONS}}|{{CARDS}}")
        self.assertTrue(out.startswith("1|"))
        self.assertIn('value="other"', out)
        self.assertNotIn("{{", out)

    def test_no_alternative_shows_call_to_action(self):
        e = good(); e["alternatives"] = []
        self.assertIn("add one", pdlib.render_card(e))

    def test_repo_data_is_valid(self):
        entries = pdlib.load_entries()
        self.assertGreaterEqual(len(entries), 1)

    def test_launch_threshold_ten_verified_entries(self):
        entries = pdlib.load_entries()
        self.assertGreaterEqual(sum(1 for e in entries if e["verified"]), 10)


class VerificationAndLinksTests(unittest.TestCase):
    def test_verified_needs_two_distinct_sources(self):
        e = good(); e["sources"] = ["https://example.com/a", "https://example.com/a"]
        self.assertIn("verified entries need at least two distinct sources", pdlib.validate_entry(e))

    def test_unverified_single_source_ok(self):
        e = good(); e["sources"] = ["https://example.com/a"]; e["verified"] = False
        self.assertEqual(pdlib.validate_entry(e), [])

    def test_contrib_url_local_and_repo(self):
        self.assertEqual(pdlib.contrib_url(), "CONTRIBUTING.txt")
        self.assertEqual(pdlib.contrib_url("https://github.com/x/y/"),
                         "https://github.com/x/y/blob/main/CONTRIBUTING.md")

    def test_page_uses_contrib_link_everywhere(self):
        e = good(); e["alternatives"] = []
        url = "https://github.com/x/y/blob/main/CONTRIBUTING.md"
        out = pdlib.render_page([e], "{{CARDS}}<a href=\"{{CONTRIB}}\">", url)
        self.assertEqual(out.count(url), 2)
        self.assertNotIn("CONTRIBUTING.md\"", out.replace(url, ""))

    def test_build_writes_site_with_local_contributing(self):
        import subprocess
        root = Path(pdlib.__file__).parent
        r = subprocess.run([sys.executable, "build.py"], cwd=root, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((root / "site" / "CONTRIBUTING.txt").exists())
        self.assertIn('href="CONTRIBUTING.txt"', (root / "site" / "index.html").read_text())
        data = json.loads((root / "site" / "devices.json").read_text())
        self.assertEqual(len(data), len(pdlib.load_entries()))

    def test_real_template_has_header_contribute_link(self):
        root = Path(pdlib.__file__).parent
        tpl = (root / "template.html").read_text()
        out = pdlib.render_page([good()], tpl, "https://github.com/x/y/blob/main/CONTRIBUTING.md")
        self.assertIn('class="cta"', out)
        self.assertNotIn("{{", out)


if __name__ == "__main__":
    unittest.main()
