"""Trilogy cross-promo band guards (text-level, no build deps)."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUILD_SITE = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8")


class TrilogyBandTest(unittest.TestCase):
    def test_band_present_with_all_three_layers(self):
        self.assertIn('class="trilogy-band"', BUILD_SITE)
        self.assertIn("Part of the Agent-Ready trilogy", BUILD_SITE)
        for url in (
            "https://apm.salnikov.no/?utm_source=webmcp&utm_medium=cross-promo&utm_campaign=trilogy-jan4&utm_content=apm",
            "https://aw.salnikov.no/?utm_source=webmcp&utm_medium=cross-promo&utm_campaign=trilogy-jan4&utm_content=aw",
            "https://salnikov.gumroad.com/l/tools-not-clicks?utm_source=webmcp&utm_medium=cross-promo&utm_campaign=trilogy-jan4&utm_content=gumroad",
        ):
            self.assertIn(url, BUILD_SITE)

    def test_band_cta_and_offer(self):
        self.assertIn('class="trilogy-cta"', BUILD_SITE)
        self.assertIn("https://isainative.substack.com/subscribe?utm_source=webmcp", BUILD_SITE)
        self.assertIn("TRILOGY10", BUILD_SITE)
        self.assertIn("Get the two free PDFs (APM + Agentic Workflows)", BUILD_SITE)
        self.assertNotIn("all three PDFs", BUILD_SITE)

    def test_band_wired_into_homepage_only(self):
        self.assertIn("body=hero + contents + cta + TRILOGY_BAND", BUILD_SITE)
        self.assertEqual(BUILD_SITE.count("TRILOGY_BAND"), 2)  # definition + homepage use

    def test_buy_cta_and_beacon_untouched(self):
        self.assertIn("Buy PDF + EPUB — $39", BUILD_SITE)
        self.assertIn("static.cloudflareinsights.com/beacon.min.js", BUILD_SITE)


if __name__ == "__main__":
    unittest.main()
