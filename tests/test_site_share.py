"""Share/SEO hygiene of the web edition: og:image card, Twitter card, JSON-LD, llms.txt.

Text-level checks only, so they run without the site build dependencies; the
build itself is exercised by CI's build-editions step and infra/check_site.py.
"""
import base64
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "theme" / "site" / "templates"


class ShareCardTests(unittest.TestCase):
    def test_card_is_a_1200x630_png(self):
        b64 = (ROOT / "theme" / "site" / "og-share-card.png.b64").read_text(encoding="utf-8")
        png = base64.b64decode(b64)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", png[16:24])  # IHDR dimensions
        self.assertEqual((width, height), (1200, 630))

    def test_every_template_carries_the_large_image_card(self):
        for name in ("index.html", "page.html", "plain.html"):
            with self.subTest(template=name):
                text = (TEMPLATES / name).read_text(encoding="utf-8")
                self.assertIn('<meta property="og:image" content="{{og_image}}">', text)
                self.assertIn('<meta property="og:image:width" content="1200">', text)
                self.assertIn('<meta property="og:image:height" content="630">', text)
                self.assertIn('<meta property="og:image:alt" content="{{og_image_alt}}">', text)
                self.assertIn('<meta name="twitter:card" content="summary_large_image">', text)
                self.assertIn('<meta name="twitter:image" content="{{og_image}}">', text)
                self.assertIn("{{json_ld}}", text)

    def test_build_emits_card_json_ld_and_llms_txt(self):
        build = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8")
        self.assertIn('OG_IMAGE_PATH = "assets/og-share-card.png"', build)
        self.assertIn('"@type": "Book"', build)
        self.assertIn("json_ld=True", build)  # homepage structured data
        self.assertIn('(out / "llms.txt")', build)
        self.assertIn('ISBN_PDF = "978-82-94368-01-3"', build)
        self.assertIn('ISBN_EPUB = "978-82-94368-00-6"', build)
        self.assertIn('"isbn": [ISBN_PDF, ISBN_EPUB]', build)
        self.assertIn("{ISBN_LINE}", build)


if __name__ == "__main__":
    unittest.main()
