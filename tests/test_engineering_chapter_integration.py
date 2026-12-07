"""Engineering insertion preserves the eighth chapter across build boundaries."""
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / directory) for directory in ('book', 'tools', 'book-models')]
import build_book as bb
import check_blank_pages as blanks
import link_integrity_check as links
import mage_latex as ml


class EngineeringChapterIntegrationTests(unittest.TestCase):
    def test_stable_chapter_references_keep_their_identity_after_insertion(self):
        self.assertEqual(bb._apply_part_refs(
            '{{chapter:engineering|titled}}; {{chapter:problem}}; '
            '{{chapter:profession|link:The Profession}}'),
            'Chapter 1 (Engineering); Chapter 2; [The Profession](part-8-intro.html)')
        self.assertNotIn(9, bb._CHAPTER_LABELS.values())

    def test_discovery_and_link_validation_include_profession_and_conclusion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in ('part1/1.1-engineering-a-product.md',
                             'part8/8.1-reorganization-of-se.md',
                             'conclusion/9.1-the-part-that-stays-yours.md'):
                source = root / 'book' / relative
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text('A chapter.\n')
            with patch.object(ml, 'ROOT', root), patch.object(links, '_BOOK', str(root / 'book')):
                self.assertEqual(len(ml.author_sources()), 3)
                self.assertIn('8.1-reorganization-of-se', links.valid_chapter_slugs())
                self.assertIn('9.1-the-part-that-stays-yours', links.valid_chapter_slugs())
                self.assertEqual(links.valid_parts(), {1, 8})

    def test_chapter_eight_is_numbered_in_native_contents(self):
        records = [dict(slug='part-8-intro', part=8, chapter=0,
                        part_title='The Profession', chapter_title='The Profession', is_part_page=True),
                   dict(slug='8.1-reorganization-of-se', part=8, chapter=1,
                        part_title='The Profession', chapter_title='The Reorganization of Software Work')]
        selected = {'chapter:' + row['slug'] for row in records}
        with patch.object(ml, 'inline', side_effect=lambda text: text):
            output = ml.print_contents(records, selected)
        self.assertIn('Chapter 8: The Profession', output)
        self.assertIn('8.1 The Reorganization of Software Work', output)

    def test_native_chapter_eight_uses_numbered_sections_and_original_counters(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            record = dict(slug='8.1-example', part=8, chapter=1,
                          part_title='The Profession', chapter_title='Example',
                          body_md='A short passage.', _index_anchors={},
                          _heading_destinations={}, _build_directory='.',
                          _figure_start=7, _table_start=2)
            def migrate(_source, target, **_kwargs):
                target.write_text(r'\chapter{Example}' + '\nA short passage.\n')
            with patch.object(ml, 'ROOT', root), patch.object(ml, 'migrate', side_effect=migrate), \
                    patch.object(ml, 'inline', side_effect=lambda text: text):
                output = root / ml._prepare_record((0, record))
            text = output.read_text()
            self.assertIn(r'\section{Example}\label{chapter:8.1-example}', text)
            self.assertIn(r'\setcounter{chapter}{8}', text)
            self.assertIn(r'\setcounter{section}{0}', text)
            self.assertIn(r'\setcounter{figure}{7}\setcounter{table}{2}', text)

    def test_split_roster_keeps_eight_chapters_then_unnumbered_conclusion(self):
        chapters = [SimpleNamespace(part=n, slug=f'part-{n}-intro') for n in range(1, 9)]
        chapters.append(SimpleNamespace(part=9, slug='9.1-the-part-that-stays-yours', is_matter=True))
        sections = bb._pdf_split_sections(SimpleNamespace(chapters=chapters))
        self.assertEqual([name for name, _ in sections],
                         [f'Chapter{n}' for n in range(1, 9)] + ['Conclusion'])

    def test_gallery_caption_citations_reach_the_source_bibliography(self):
        page = dict(slug='1.5-example', part=1, chapter=5,
                    chapter_title='Verification', part_title='Engineering',
                    body_md='First [cite: iso15288-2023].\n\n'
                    '<!-- figure: assets/engineering-v.svg | '
                    'A diagram [cite: nasa2016systems]. -->')
        bb._number_citations('unrelated', '[cite: nasa2016systems]')
        entries, _ = bb._collect_floats([page], {})
        expected = '#wc-' + bb._cite_ns(page['slug']) + '-2'
        self.assertIn('href="' + expected + '"', entries[0]['html'])
        gallery = bb.build_figures_page([page], entries)
        self.assertIn('href="1.5-example.html' + expected + '"', gallery)
        self.assertNotIn('href="#wc-', gallery)
        self.assertNotIn('class="cite-note"', gallery)

    def test_chapter_eight_opener_is_an_intentional_page_boundary(self):
        page = SimpleNamespace(text='Chapter 8 The Profession', squish='chapter8theprofession',
                               landscape=False, body_words=[object()])
        self.assertTrue(blanks._page_is_divider(page, 'questionthischapteranswers'))
        self.assertEqual(blanks._next_page_excuses(page, []), 'next page is a Part divider')


if __name__ == '__main__':
    unittest.main()
