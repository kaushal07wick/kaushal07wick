import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from links import products, tile

ROOT = Path(__file__).resolve().parent.parent


class LinkTests(unittest.TestCase):
    def test_profile_images(self):
        readme = (ROOT / "README.md").read_text()
        for src in re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme):
            self.assertTrue((ROOT / src).is_file(), src)
            if src.endswith(".svg"):
                ElementTree.parse(ROOT / src)
        for image in re.findall(r"<img\b[^>]*>", readme):
            self.assertRegex(image, r'alt="[^"]+"')

    def test_project_row(self):
        readme = (ROOT / "README.md").read_text()
        tiles = re.findall(r'<a\s+href="[^"]+"[^>]*><picture>.*?</picture></a>', readme, re.DOTALL)
        self.assertEqual(len(tiles), 4)
        # Whitespace between inline pictures can wrap the last project on GitHub.
        self.assertIn("".join(tiles), readme)
        for markup, product in zip(tiles, products, strict=True):
            self.assertNotRegex(markup, r">\s+<")
            self.assertIn(f'alt="{product[1]} · ', markup)
            for mobile in (False, True):
                stem = Path(product[0]).stem + ("-mobile" if mobile else "")
                path = f"assets/{stem}.svg"
                self.assertIn(f'"{path}"', markup)
                self.assertEqual((ROOT / path).read_text(), tile(*product, mobile))
