import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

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
        tiles = re.findall(
            r'<a\s+href="https://github\.com/kaushal07wick/[^"]+".*?</a>',
            readme,
            re.DOTALL,
        )
        self.assertEqual(len(tiles), 3)
        # Whitespace between inline pictures wraps the third project on GitHub.
        self.assertIn("".join(tiles), readme)
        for tile in tiles:
            self.assertNotRegex(tile, r">\s+<")
