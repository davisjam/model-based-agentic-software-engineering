"""Authored native anchors must survive into the web and EPUB renderer."""
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'book')]
import mage_latex
import build_book
import book_ir


class DeepHeadingTests(unittest.TestCase):
    def test_all_heading_levels_preserve_semantics_and_anchors(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                raw = '#' * level + ' Engineering question {#question}'
                expected = f'<h{level} id="question">Engineering question</h{level}>'
                self.assertEqual(book_ir.classify_render_block(raw), book_ir.BlockKind.HEADING)
                self.assertEqual(build_book._render_heading(raw), expected)
                self.assertEqual(build_book.md_to_html(raw), expected)


    def test_starred_heading_attributes_do_not_leak(self):
        for attrs in ('{#reuse .unnumbered}', '{.unnumbered}', '{#reuse .unnumbered .unlisted}'):
            with self.subTest(attrs=attrs):
                result = build_book.md_to_html('### Reuse Across Tasks ' + attrs)
                self.assertNotIn('unnumbered', result)
                self.assertNotIn('{', result)
                self.assertIn('Reuse Across Tasks</h3>', result)
                if '#reuse' in attrs:
                    self.assertIn('id="reuse"', result)

    def test_unnumbered_section_does_not_advance_numbering(self):
        result = build_book.md_to_html(
            '## First {#first}\n\n## Aside {#aside .unnumbered}\n\n## Second {#second}',
            section_prefix='6.2')
        self.assertIn('<h2 id="aside">Aside</h2>', result)
        self.assertIn('6.2.2</span> Second', result)
        self.assertNotIn('6.2.3', result)


@unittest.skipUnless(shutil.which('pandoc'), 'Pandoc required')
class HeadingAnchorTests(unittest.TestCase):
    def project(self, native):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source, output = root / 'chapter.tex', root / 'chapter.md'
            source.write_text(native)
            source.with_suffix('.assets.json').write_text('[]\n')
            with patch.object(mage_latex, 'ROOT', root):
                mage_latex.compatibility(source, output)
            return output.read_text()

    def test_explicit_natural_slug_resolves_in_rendered_heading(self):
        text = self.project(r'''\chapter{Fixture}
\section{Exploring Alternative Reasoning Engines}\label{exploring-alternative-reasoning-engines}
See \hyperref[exploring-alternative-reasoning-engines]{this section}.
''')
        heading = next(line for line in text.splitlines() if line.startswith('## '))
        html = build_book._render_heading(heading)
        self.assertIn('id="exploring-alternative-reasoning-engines"', html)
        self.assertIn('](#exploring-alternative-reasoning-engines)', text)

    def test_automatic_and_unlabeled_headings_do_not_gain_authored_ids(self):
        text = self.project(r'''% mage-auto-heading: automatic-heading
\chapter{Fixture}
\section{Automatic Heading}\label{heading:automatic-heading}
\section{Unlabeled Heading}
\section{Custom Heading}\label{stable-custom-anchor}
''')
        self.assertIn('## Automatic Heading\n', text)
        self.assertIn('## Unlabeled Heading\n', text)
        self.assertIn('## Custom Heading {#stable-custom-anchor}', text)
        self.assertNotIn('{#fixture}', text)

    def test_explicit_natural_slug_survives_inside_an_inset(self):
        text = self.project(r'''\chapter{Fixture}
\begin{bookbox}{inset}{A case}\label{case}
\subsection{Details}\label{details}
Read \hyperref[details]{the details}.
\end{bookbox}
''')
        self.assertIn('Details {#details}', text)
        self.assertIn('](#details)', text)

    def test_cross_chapter_heading_link_targets_the_corresponding_web_page(self):
        text = self.project(r'''\chapter{Summary}
Read \hyperref[1.4-the-agentic-substrate:heading:probabilistic-work-needs-external-enforcement]{\emph{Probabilistic Work Needs External Enforcement}}.
''')
        self.assertIn('(1.4-the-agentic-substrate.html#probabilistic-work-needs-external-enforcement)', text)
        self.assertIn('Probabilistic Work Needs External Enforcement', text)
        self.assertNotIn(':heading:', text)


if __name__ == '__main__':
    unittest.main()
