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
        "sources": ["https://example.com/a"], "verified": True,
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


if __name__ == "__main__":
    unittest.main()
