"""Index search forms can differ from the displayed concept name."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'book'))
import build_book as book


class IndexAliasTests(unittest.TestCase):
    def test_alias_finds_callbacks_without_creating_definition_or_extra_term(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'index-terms.md').write_text(
                '- Function approximation @ch02\n'
                '<!-- index-alias: Function approximation | function approximator -->\n')
            with patch.object(book, 'HERE', root):
                book._index_aliases.cache_clear()
                try:
                    self.assertEqual(book._load_index_terms(), ['Function approximation'])
                    pages = [{'slug': str(i)} for i in (2, 4, 7, 8)]
                    scan = [(i, text, [], page) for i, (text, page) in enumerate(zip([
                        'a general-purpose function approximator',
                        'foundation models as function approximators',
                        'function approximation and engineering',
                        'unrelated discussion',
                    ], pages))]
                    self.assertEqual(book._scan_term_refs('Function approximation', scan), pages[:3])
                finally:
                    book._index_aliases.cache_clear()


if __name__ == '__main__':
    unittest.main()
