"""Trilogy cross-promo band v2 guards (text-level, no build deps)."""
import base64
import hashlib
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUILD_SITE = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8")
BAND = BUILD_SITE.split("TRILOGY_BAND = '''")[1].split("'''")[0]
CONFIG = (ROOT / "staticwebapp.config.json").read_text(encoding="utf-8")


class TrilogyBandTest(unittest.TestCase):
    def test_vertical_centered_band_with_all_three_layers(self):
        self.assertIn('class="trilogy-band"', BAND)
        self.assertIn("max-width:760px", BAND)
        self.assertIn("margin:40px auto 0", BAND)
        self.assertIn('<ol class="trilogy-layers">', BAND)
        self.assertNotIn("trilogy-grid", BAND)
        self.assertIn("Part of the Agent-Ready trilogy", BAND)
        for text in (
            "Layer 1 · Agent context",
            "The Missing Package Manager",
            "Layer 2 · Automation",
            "GitHub Agentic Workflows",
            "Layer 3 · Web surface",
            "Tools, Not Clicks",
        ):
            self.assertIn(text, BAND)
        for url in (
            "https://apm.salnikov.no/?utm_source=webmcp&amp;utm_medium=cross-promo&amp;utm_campaign=trilogy-jan4&amp;utm_content=apm",
            "https://aw.salnikov.no/?utm_source=webmcp&amp;utm_medium=cross-promo&amp;utm_campaign=trilogy-jan4&amp;utm_content=aw",
        ):
            self.assertIn(url, BAND)

    def test_current_book_is_layer3_single_block_no_prices(self):
        self.assertIn("trilogy-layer trilogy-layer-current", BAND)
        self.assertIn("It’s this book", BAND)
        # WebMCP is one block: no separate paid-edition card, no prices in the band.
        self.assertEqual(BAND.count('"trilogy-layer"') + BAND.count('trilogy-layer trilogy-layer-current'), 3)
        self.assertNotIn("$", BAND)
        self.assertNotIn("gumroad", BAND.lower())
        self.assertNotIn("TRILOGY10", BAND)
        self.assertNotIn("Paid edition", BAND)

    def test_band_cta_hover_keeps_dark_text(self):
        self.assertIn('class="trilogy-cta"', BAND)
        self.assertIn("https://isainative.substack.com/subscribe?utm_source=webmcp", BAND)
        self.assertIn("Get the two free PDFs (APM + Agentic Workflows)", BAND)
        self.assertNotIn("all three PDFs", BAND)
        self.assertIn(".trilogy-cta:hover,.trilogy-cta:focus-visible{background:#ffb63e;color:#1a1205}", BAND)

    def test_csp_style_hash_matches_band(self):
        style = re.search(r"<style>(.*?)</style>", BAND, re.S).group(1)
        digest = base64.b64encode(hashlib.sha256(style.encode("utf-8")).digest()).decode()
        self.assertIn(f"style-src 'self' 'sha256-{digest}'", CONFIG)

    def test_band_wired_into_homepage_only(self):
        self.assertIn("body=hero + contents + cta + TRILOGY_BAND", BUILD_SITE)
        self.assertEqual(BUILD_SITE.count("TRILOGY_BAND"), 2)  # definition + homepage use

    def test_buy_cta_and_beacon_untouched(self):
        # Site shows no price (Maxim, 2026-12-27); price lives on Gumroad.
        self.assertIn(">Buy PDF + EPUB</a>", BUILD_SITE)
        self.assertIn(">Buy on Gumroad</a>", BUILD_SITE)
        self.assertNotIn("Buy PDF + EPUB — $", BUILD_SITE)
        self.assertNotIn("Buy on Gumroad — from $", BUILD_SITE)
        self.assertNotIn("Reader $39 at launch", BUILD_SITE)
        self.assertEqual(BUILD_SITE.count(">Buy the PDF + EPUB</a>"), 2)  # footer + reading CTA
        self.assertNotIn("Buy the PDF + EPUB ($", BUILD_SITE)
        self.assertIn("static.cloudflareinsights.com/beacon.min.js", BUILD_SITE)


if __name__ == "__main__":
    unittest.main()
