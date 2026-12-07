"""Chapter renumbering preserves published URLs without shadowing live pages."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from tools import publish_book_layout as publication


class ChapterRedirectTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.site = Path(self.directory.name)
        self.mage = self.site / "book/mage-book"
        self.mage.mkdir(parents=True)
        self.redirects = json.loads(Path(publication._REDIRECTS).read_text())
        for target in set(self.redirects.values()):
            (self.mage / target).write_text("<html>Current chapter</html>")

    def publish(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return publication.relocate(str(self.site))

    def test_old_urls_in_both_homes_point_to_current_chapters(self):
        self.assertEqual(self.publish(), 0)
        for old, new in self.redirects.items():
            self.assertIn(f'url={new}', (self.mage / old).read_text())
            self.assertIn(f'url=mage-book/{new}', (self.site / "book" / old).read_text())
            self.assertEqual((self.mage / new).read_text(), "<html>Current chapter</html>")

    def test_missing_target_refuses_publication(self):
        (self.mage / "2.1-the-printer.html").unlink()
        self.assertEqual(self.publish(), 1)
        self.assertFalse((self.mage / "1.1-the-printer.html").exists())

    def test_existing_page_is_not_overwritten(self):
        old = self.mage / "1.1-the-printer.html"
        old.write_text("Existing content")
        self.assertEqual(self.publish(), 1)
        self.assertEqual(old.read_text(), "Existing content")


if __name__ == "__main__":
    unittest.main()
