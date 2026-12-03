"""Positive and negative controls for the rendered-color publication gate."""
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import fitz
from pdf_monochrome import inspect_monochrome, assert_monochrome


class MonochromeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'fixture.pdf'

    def fixture(self, paint):
        with fitz.open() as doc:
            cover = doc.new_page(width=100, height=100)
            cover.draw_rect((0, 0, 100, 100), fill=(1, .2, 0))
            page = doc.new_page(width=100, height=100)
            page.insert_text((5, 20), 'Gray text', fontsize=8, color=(.3, .3, .3))
            page.draw_rect((5, 30, 90, 50), fill=(.95, .95, .95))
            paint(page)
            doc.save(self.path)

    def test_colored_cover_and_grayscale_interior_pass(self):
        self.fixture(lambda page: None)
        self.assertEqual(inspect_monochrome(self.path), [])
        self.assertEqual(len(inspect_monochrome(self.path, exempt_pages=0)), 1)

    def test_colored_citation_fails(self):
        self.fixture(lambda page: page.insert_text((5, 70), '[144]', color=(.6, .25, .07)))
        with self.assertRaisesRegex(RuntimeError, 'p2:'):
            assert_monochrome(self.path)

    def test_ci_grayscale_compositing_rounding_passes(self):
        self.fixture(lambda page: None)
        # Observed RGB from DeviceGray artwork in the frozen CI build. Model the
        # renderer output because its exact rounding varies by MuPDF version.
        pix = SimpleNamespace(width=1, height=1, samples=bytes((134, 136, 134)))
        with patch.object(fitz.Page, 'get_pixmap', return_value=pix):
            self.assertEqual(inspect_monochrome(self.path), [])

    def test_tint_just_outside_rounding_tolerance_fails(self):
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 5, 5), False)
        pix.clear_with(0)
        pix.set_pixel(2, 2, (100, 103, 100))
        self.fixture(lambda page: page.insert_image((5, 60, 30, 85), pixmap=pix))
        self.assertEqual(len(inspect_monochrome(self.path)), 1)

    def test_colored_vector_fails(self):
        self.fixture(lambda page: page.draw_line((5, 65), (90, 65), color=(.5, .4, .7)))
        self.assertEqual(len(inspect_monochrome(self.path)), 1)

    def test_colored_image_fails(self):
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 5, 5), False)
        pix.clear_with(0)
        pix.set_pixel(2, 2, (255, 0, 0))
        self.fixture(lambda page: page.insert_image((5, 60, 30, 85), pixmap=pix))
        self.assertEqual(len(inspect_monochrome(self.path)), 1)

    def test_visible_annotation_fails(self):
        def paint(page):
            annotation = page.add_rect_annot((5, 60, 90, 85))
            annotation.set_colors(stroke=(1, 0, 0))
            annotation.update()
        self.fixture(paint)
        self.assertEqual(len(inspect_monochrome(self.path)), 1)


if __name__ == '__main__':
    unittest.main()
