#!/usr/bin/env python3
"""Native LaTeX manuscript, deterministic web/model projections, and strict PDF builds."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import hashlib
import inspect
from mage_assets import render_svg_cached
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'book'))
import book_ir
import build_book as bb

# Safety envelope for artwork compilation, shared with the native TikZ audit.
# This is not a layout target: teaching figures must share pages with prose.
# The print-layout pass controls placement; dense sources need compact geometry
# rather than automatic font shrinking to meet that editorial requirement.
FIGURE_WIDTH_BP = 450
FIGURE_HEIGHT_BP = 560
FIGURE_HEIGHT_OPTION = f'height={FIGURE_HEIGHT_BP}bp'
# These originals have extended explanatory captions. Artwork and caption
# together occupy a figure page; the paired native trials have shorter captions.
FIGURE_HEIGHT_OVERRIDES_BP = {
    'modeling-history': 490,
    'mage-dynamic-model': 540,
    'fig-h-change': 525,
    'fig-h-incident': 525,
}


def pandoc(text, source='markdown', target='latex', *extra):
    if target == 'latex': extra = (*extra, '--syntax-highlighting=none')
    result = subprocess.run(['pandoc', '-f', source, '-t', target, '--wrap=none', *extra], input=text + "\n", text=True, capture_output=True, check=True)
    if result.stderr.strip():
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


FOOTNOTES = {}

def prepare(text):
    # Display equations use explicit equation directives in the book IR.
    # Pandoc's escaped literal brackets must not become display-math delimiters
    # when the print reader enables single-backslash inline math. Entities retain
    # the literal brackets without changing code spans or actual \(inline math\).
    text = re.sub(r'(`+).*?\1|\\([\[\]])',
                  lambda m: m[0] if m[1] else '&#' + str(ord(m[2])) + ';',
                  text, flags=re.S)
    while '[note:' in text:
        start = text.index('[note:')
        end, depth = start + 6, 1
        while depth:
            if text[end] == '[': depth += 1
            elif text[end] == ']': depth -= 1
            end += 1
        note = text[start + 6:end - 1].strip()
        text = text[:start] + r'`\mageaside{' + inline(note) + '}`{=latex}' + text[end:]
    # A span keeps this raw inline separate from any preceding code span:
    # otherwise `name` followed by `\magefootnote...` merges the backtick runs.
    text = bb._FOOTNOTE_REF_RE.sub(lambda m: r'[`\magefootnote{' + m[1] + '}{' + inline(FOOTNOTES[m[1]]) + '}`{=latex}]{}', text)
    text = re.sub(r'\[cite:\s*([^\]]+)\]', lambda m: r'`\citep{' + m[1].strip().replace(';', ',') + '}`{=latex}', text)
    text = re.sub(r'\[ref:([^\]]+)\]', lambda m: r'`\autoref{' + m[1] + '}`{=latex}', text)
    text = re.sub(r'(?<!\()\{\{([^}]+)\}\}', lambda m: r'`\magevalue{' + m[1] + '}`{=latex}', text)
    # Chapter references resolve through the existing identity registry; links remain
    # portable to the online complete edition while this is a standalone chapter.
    return text


def inline(text):
    return pandoc(prepare(text), 'markdown-smart+raw_attribute+tex_math_single_backslash', 'latex')


def unique_labels(text):
    seen = {}
    def label(match):
        key = match[1]
        count = seen.get(key, 0)
        seen[key] = count + 1
        return r'\label{' + key + ('-' + str(count) if count else '') + '}'
    return re.sub(r'\\label\{([^}]+)\}', label, text)


def normalize_markdown_directives(text):
    """Separate manuscript directives without changing literal fenced examples."""
    def normalize(prose):
        # The book IR recognizes single-line equation markers. Standalone
        # metadata also needs paragraph boundaries to survive Pandoc as a block.
        prose = re.sub(r'<!--\s*eq:\s*(.*?)\s*-->',
                       lambda m: '<!-- eq: ' + ' '.join(m[1].splitlines()) + ' -->',
                       prose, flags=re.S)
        return re.sub(r'(?m)^(<!--[^\n]*-->)$', r'\n\1\n', prose)

    result, prose = [], []
    fence = None
    for line in text.splitlines(keepends=True):
        # A quoted fence becomes an ordinary fence when its inset is recursed.
        candidate = re.sub(r'^(?:[ \t]*>[ \t]*)*', '', line).lstrip(' \t')
        marker = re.match(r'(`{3,}|~{3,})(.*)$', candidate.rstrip('\r\n'))
        if fence is None and marker:
            result.append(normalize(''.join(prose)))
            prose = []
            fence = marker[1]
            result.append(line)
        elif fence is not None:
            result.append(line)
            if (marker and marker[1][0] == fence[0]
                    and len(marker[1]) >= len(fence) and not marker[2].strip()):
                fence = None
        else:
            prose.append(line)
    result.append(normalize(''.join(prose)))
    return ''.join(result)


def migrate(source: Path, destination: Path, driver_enabled=True, raw_override=None):
    source, destination = source.resolve(), destination.resolve()
    raw = source.read_text() if raw_override is None else raw_override
    global FOOTNOTES
    raw, FOOTNOTES = bb.collect_footnote_defs(raw)
    title_match = re.search(r'<!-- chapter-title:\s*(.*?)\s*-->', raw) or re.search(r'^# (.+)$', raw, re.M)
    title = title_match[1] if title_match else source.stem
    destination.parent.mkdir(parents=True, exist_ok=True)
    assets = []
    def render_blocks(body):
        # Insets contain the same figure and editorial directives as the chapter.
        # Parse their bodies as blocks; Pandoc's inline path drops HTML comments.
        body = normalize_markdown_directives(body)
        rec = dict(slug=source.stem, part=2, chapter=1, title=title, body_md=body)
        chapter = book_ir._parse_chapter(rec)
        result = []
        pending_caption = None
        pending_label = None
        for index, block in enumerate(chapter.blocks):
            text = block.raw
            if block.kind is book_ir.BlockKind.DIRECTIVE:
                result.extend('% ' + line for line in text.splitlines())
                match = re.match(r'<!--\s*(label|table):\s*(.*?)\s*-->', text)
                if match and match[1] == 'label': pending_label = match[2]
                if match and match[1] == 'table': pending_caption = match[2]
                continue
            if block.kind is book_ir.BlockKind.FIGURE:
                match = re.match(r'<!-- figure:\s*(.*?)\s*\|\s*(.*?)\s*-->', text, re.S)
                if not match: raise ValueError(text)
                asset, caption = match.groups()
                short_match = re.search(r'\s*\[short:\s*(.*?)\]', caption)
                short = '[' + inline(short_match[1]) + ']' if short_match else ''
                caption = re.sub(r'\s*\[short:.*?\]', '', caption)
                path = ROOT / 'book' / asset
                if not path.exists(): raise FileNotFoundError(path)
                pdf = ROOT / 'book/latex/assets' / (path.stem + '-' + hashlib.sha256(str(path.relative_to(ROOT)).encode()).hexdigest()[:10] + '.pdf')
                pdf.parent.mkdir(parents=True, exist_ok=True)
                if path.suffix == '.svg':
                    render_svg_cached(path, pdf)
                else: pdf = path
                assets.append({'source': str(path.relative_to(ROOT)), 'pdf': str(pdf.relative_to(ROOT))})
                label = block.label or pending_label
                result.append('\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=\\linewidth]{' + str(pdf.relative_to(ROOT)) + '}\n\\caption' + short + '{' + inline(caption) + '}\n' + (r'\label{' + label + '}\n' if label else '') + r'\end{figure}')
                pending_label = None
            elif block.kind is book_ir.BlockKind.BLOCKQUOTE:
                inner = re.sub(r'^> ?', '', text, flags=re.M)
                match = re.match(r'####\s+(.*?)\s*\{#([^}]+)\}\n+', inner)
                if match:
                    heading, label = match.groups()
                    prefix = re.match(r'^(?:Inset|MAGE Move|Definition)\s*[—–-]\s*', heading)
                    family = ('Definition' if heading.startswith('Definition') else
                              'move' if heading.startswith('MAGE Move') else 'inset')
                    result.append(('% mage-box-prefix: ' + (prefix[0] if prefix else '')).rstrip())
                    box_title = heading[prefix.end():] if prefix else heading
                    result.append(r'\begin{bookbox}{' + family + '}{' + inline(box_title) + '}\n' + r'\label{' + label + '}\n' + render_blocks(inner[match.end():]) + '\n' + r'\end{bookbox}')
                else: result.append(inline(re.sub(r'^(>\s*)#(#{1,5} )', r'\1\2', text, flags=re.M)))
            elif block.kind is book_ir.BlockKind.TABLE:
                pending_caption = block.caption
                pending_label = block.label
                ast = json.loads(pandoc(prepare(text), 'markdown-smart+raw_attribute+tex_math_single_backslash', 'json'))
                table = ast['blocks'][0]
                if pending_caption:
                    caption = re.sub(r'\s*\[short:.*?\]', '', pending_caption)
                    caption_ast = json.loads(pandoc(prepare(caption), 'markdown-smart+raw_attribute+tex_math_single_backslash', 'json'))
                    short_match = re.search(r'\[short:\s*(.*?)\]', pending_caption)
                    short = json.loads(pandoc(prepare(short_match[1]), 'markdown-smart+raw_attribute', 'json'))['blocks'][0]['c'] if short_match else None
                    table['c'][1] = [short, caption_ast['blocks']]
                if pending_label: table['c'][0][0] = pending_label
                latex = pandoc(json.dumps(ast), 'json', 'latex')
                result.append('{\\footnotesize\n' + latex + '\n}')
                pending_label = pending_caption = None
            elif block.kind is book_ir.BlockKind.CODE:
                language = text.splitlines()[0].lstrip('`').strip()
                result.append('% mage-code-language: ' + (language or 'text') + '\n' + pandoc(text, 'markdown', 'latex'))
            elif block.kind is book_ir.BlockKind.EQ:
                equation = re.match(r'<!-- eq:\s*(.*?)\s*-->', text, re.S)[1]
                equation = re.sub(r'(?<!\\)\$', lambda m: r'\$', equation)
                display = '\\[\n' + equation + '\n\\]'
                # A blank line here ends the lead-in paragraph and makes TeX
                # insert an empty line above the displayed equation.
                if index and chapter.blocks[index - 1].kind is book_ir.BlockKind.PARA:
                    result[-1] += '\n' + display
                else:
                    result.append(display)
            elif block.kind is book_ir.BlockKind.OTHER and block.directive == 'coda-rule':
                result.append(r'\magerule{}')
            elif block.kind is book_ir.BlockKind.HEADING and block.heading_level == 1:
                result.append(r'\chapter{' + inline(title) + '}')
            elif block.kind is book_ir.BlockKind.HEADING:
                result.append(inline(text[1:]))
            elif block.kind in { book_ir.BlockKind.PARA, book_ir.BlockKind.LIST, book_ir.BlockKind.ORDERED_LIST, book_ir.BlockKind.CODE}:
                result.append(inline(text))
            else:
                raise ValueError(f'Unsupported manuscript block: {block.kind}: {text[:100]}')
        return '\n\n'.join(result)

    native = '% Authoritative LaTeX manuscript; Markdown is a generated compatibility projection.\n\n' + render_blocks(raw)
    native = re.sub(r'(\\(?:sub)*section\*?\{[^\n]+\}\\label\{)([^}]+)(\})', lambda m: m[1] + 'heading:' + m[2] + m[3], native)
    explicit = set(re.findall(r'\{#([A-Za-z0-9_-]+)\}', raw))
    auto = [label for label in re.findall(r'\\label\{heading:([^}]+)\}', native) if label not in explicit]
    native = '\n'.join('% mage-auto-heading: ' + label for label in auto) + '\n' + native
    destination.write_text(unique_labels(native) + '\n')
    destination.with_suffix('.assets.json').write_text(json.dumps(assets, indent=2) + '\n')
    if not driver_enabled: return
    bibliography = (ROOT / 'book/references.bib').read_text()
    bibliography = re.sub(r'^%.*$', '', bibliography, flags=re.M)
    (destination.parent / 'references.bib').write_text(bibliography)
    driver = destination.parent / 'main.tex'
    chapter_commands = '\n'.join(r'\expandafter\def\csname magechapter' + key + r'\endcsname{Chapter ' + str(number) + '}' for key, number in bb._CHAPTER_LABELS.items())
    driver.write_text(r'''\DocumentMetadata{lang=en-US,pdfversion=2.0,testphase={phase-III,table,math}}
\documentclass[11pt,openany]{book}
\usepackage[mage]{house}
\usepackage{longtable,booktabs,array,calc}
\usepackage[numbers]{natbib}
\usepackage{placeins}
% Match HTML and resolved excerpt references, including sentence-initial uses.
\renewcommand{\sectionautorefname}{Section}
\renewcommand{\subsectionautorefname}{Section}
\renewcommand{\subsubsectionautorefname}{Section}
\setlength{\emergencystretch}{2em}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{#1}
\newcommand{\magechapter}[1]{\csname magechapter#1\endcsname}
''' + chapter_commands + r'''
\begin{document}
\setcounter{chapter}{1}
\input{''' + str(destination.relative_to(ROOT)) + r'''}
\bibliographystyle{book/latex/mageplainnat}
\bibliography{''' + str(destination.parent.relative_to(ROOT)) + r'''/references}
\end{document}
''')


def argument(text, command):
    """Read a balanced mandatory TeX argument (captions can contain emphasis)."""
    start = text.index(command) + len(command)
    if text[start] == '[':
        start = text.index(']', start) + 1
    if text[start] != '{': raise ValueError(command)
    depth = 1
    pos = start + 1
    while depth:
        if text[pos] == '{' and text[pos - 1] != '\\': depth += 1
        if text[pos] == '}' and text[pos - 1] != '\\': depth -= 1
        pos += 1
    return text[start + 1:pos - 1]


def guard_native(text):
    """Pandoc's default reader discards unknown macros; audit its raw-preserving AST first."""
    ast = json.loads(pandoc(text, 'latex+raw_tex', 'json'))
    formatting = {r'\arraybackslash', r'\noalign{}', r'\endhead', r'\endlastfoot', r'\endfirsthead', r'\toprule', r'\midrule', r'\bottomrule', r'\raggedleft', r'\raggedright', r'\centering'}
    def walk(value):
        if isinstance(value, dict):
            if value.get('t') in ('RawInline', 'RawBlock') and value['c'][1].strip() not in formatting:
                raise ValueError('Unsupported LaTeX in compatibility projection: ' + repr(value))
            for child in value.values(): walk(child)
        elif isinstance(value, list):
            for child in value: walk(child)
    walk(ast)


def strip_noops(value):
    if isinstance(value, list):
        return [strip_noops(child) for child in value if not (isinstance(child, dict) and child.get('t') in ('RawInline', 'RawBlock') and child.get('c') == ['html', ''])]
    if isinstance(value, dict): return {key: strip_noops(child) for key, child in value.items()}
    return value


def compatibility(source: Path, output: Path):
    """Project native source into legacy Markdown for existing model/web consumers."""
    source = source.resolve()
    text = source.read_text().replace(r'\mbox{}', '')
    # Resolve the author's fictional names from one editable LaTeX definition
    # before extracting nested footnotes/insets. All editions inherit the same
    # names and typography through this projection, including native print.
    names = (ROOT / 'book/latex/narrative-names.tex').read_text()
    for name in ('AgentName', 'ProviderName'):
        value = argument(names, '\\newcommand{\\' + name + '}')
        text = re.sub(r'\\' + name + r'(?![A-Za-z])(?:\{\})?', lambda m: value, text)
    from latex_build import plain_table_bodies
    text = plain_table_bodies(text, preserve_labels=frozenset({'docable-evaluation-questions', 'theory-perspectives'}))
    # Print heading anchors are chapter-qualified; web/EPUB chapters are separate
    # pages. Preserve the same destination when projecting a cross-chapter link.
    text = re.sub(r'\\hyperref\[([^\]:]+):heading:([^\]]+)\]',
                  lambda m: r'\href{' + m[1] + '.html#' + m[2] + '}', text)
    box_prefixes = [value.rstrip() + ' ' if value.strip() else ''
                    for value in re.findall(r'^% mage-box-prefix:[ \t]*(.*)$', text, re.M)]
    text = re.sub(r'^% mage-box-prefix:.*$', '', text, flags=re.M)
    code_languages = re.findall(r'^% mage-code-language: (.*)$', text, re.M)
    text = re.sub(r'^% mage-code-language: .*$', '', text, flags=re.M)
    text = re.sub(r'(\\label\{)heading:([^}]+)(\})', r'\1\2\3', text)
    auto_headings = re.findall(r'^% mage-auto-heading: (.*)$', text, re.M)
    text = re.sub(r'^% mage-auto-heading: .*$', '', text, flags=re.M)
    explicit_labels = set(re.findall(r'\\label\{([^}]+)\}', text)) - set(auto_headings)

    def retain_authored_heading_ids(value):
        # Pandoc normally omits an ID equal to its automatic heading slug.
        # Our HTML/EPUB renderer needs that authored ID explicitly in Markdown.
        # Do not turn Pandoc-generated IDs into new authored anchors.
        if isinstance(value, dict):
            if value.get('t') == 'Header' and value['c'][1][0] not in explicit_labels:
                value['c'][1][0] = ''
            for child in value.values():
                retain_authored_heading_ids(child)
        elif isinstance(value, list):
            for child in value:
                retain_authored_heading_ids(child)

    synthetic_chapter = r'\chapter{' not in text
    if synthetic_chapter: text = r'\chapter{MAGEPROJECTIONONLY}' + '\n' + text
    replacements = {}
    def token(value):
        key = 'MAGETOKEN' + str(len(replacements)) + 'END'
        replacements[key] = value
        return key
    def restore_tokens(value):
        # Restore nested values before a containing block adds line prefixes.
        # A figure token expands to both a label and a figure directive.
        for _ in range(len(replacements) + 1):
            previous = value
            for key, replacement in replacements.items():
                value = value.replace(key, replacement)
            if value == previous:
                break
        if re.search(r'MAGETOKEN[0-9]+END', value):
            raise ValueError('Unresolved native-projection placeholder')
        return value
    text = re.sub(r'\\textquotesingle(?:\{\}| )', lambda m: token("'"), text)
    text = text.replace('"', token('"'))
    text = text.replace('{[}', token('[')).replace('{]}', token(']'))
    text = text.replace(r'\item[$\square$]', r'\item ' + token('☐') + ' ')
    def project_tables(ast, *, declared_only=False):
        for i, block in enumerate(ast['blocks']):
            wrapper_id = ''
            if block['t'] == 'Div' and len(block['c'][1]) == 1 and block['c'][1][0]['t'] == 'Table':
                wrapper_id = block['c'][0][0]
                block = block['c'][1][0]
            if block['t'] != 'Table': continue
            table = block['c']
            if declared_only and not (table[0][0] or wrapper_id or table[1][1]):
                continue
            caption_ast = dict(ast, blocks=table[1][1])
            caption = pandoc(json.dumps(caption_ast), 'json', 'markdown-smart-tex_math_dollars+tex_math_single_backslash', '--markdown-headings=atx')
            if table[1][0]:
                short_ast = dict(ast, blocks=[{'t':'Plain', 'c':table[1][0]}])
                caption += ' [short: ' + pandoc(json.dumps(short_ast), 'json', 'markdown-smart-tex_math_dollars+tex_math_single_backslash') + ']'
            table[1] = [None, []]
            table_id = table[0][0] or wrapper_id
            table[0][0] = ''
            def flatten(value):
                if isinstance(value, list):
                    result = []
                    for child in value:
                        if isinstance(child, dict) and child.get('t') == 'Div': result.extend(flatten(child['c'][1]))
                        else: result.append(flatten(child))
                    return result
                if isinstance(value, dict): return {k: flatten(v) for k, v in value.items()}
                return value
            block = flatten(block)
            table_md = pandoc(json.dumps(dict(ast, blocks=[block])), 'json', 'markdown-smart-tex_math_dollars+tex_math_single_backslash-multiline_tables-grid_tables-simple_tables+pipe_tables', '--markdown-headings=atx')
            table_md = re.sub(r'(?<=\|):(-+)(?=\|)', r'\1', table_md)
            markers = []
            if table_id:
                markers.append('<!-- label: ' + table_id + ' -->')
            if caption or table_id:
                markers.append('<!-- table: ' + caption + ' -->')
            text_marker = '\n'.join([*markers, table_md])
            ast['blocks'][i] = {'t':'Para', 'c':[{'t':'Str', 'c':token(text_marker)}]}
    def md(value):
        # A generated table may be locally typeset at a smaller font size.
        value = value.replace('{\\footnotesize\n', '{\n')
        guard_native(value)
        ast = json.loads(pandoc(value, 'latex', 'json'))
        def clean(value):
            if isinstance(value, list):
                result = []
                for child in value:
                    if isinstance(child, dict) and child.get('t') == 'Div':
                        children = clean(child['c'][1])
                        if len(children) == 1 and children[0].get('t') == 'Table':
                            # Pandoc stores a native table label on its wrapper.
                            attr = children[0]['c'][0]
                            attr[0] = attr[0] or child['c'][0][0]
                        result.extend(children)
                    else: result.append(clean(child))
                return result
            if isinstance(value, dict):
                # A language class makes Pandoc emit a fence. The HTML reader
                # intentionally supports fenced listings, not indented Markdown.
                if value.get('t') == 'CodeBlock' and not value['c'][0][1]:
                    value['c'][0][1] = ['text']
                if value.get('t') in ('RawInline', 'RawBlock') and value.get('c', ['', ''])[1].strip() in {r'\arraybackslash', r'\noalign{}', r'\endhead', r'\endlastfoot', r'\endfirsthead', r'\toprule', r'\midrule', r'\bottomrule', r'\raggedleft', r'\raggedright', r'\centering'}:
                    return dict(value, c=['html', ''])
                if value.get('t') in ('RawInline', 'RawBlock'):
                    raise ValueError('Unsupported LaTeX in nested projection: ' + repr(value))
                return {k: clean(v) for k,v in value.items()}
            return value
        ast = strip_noops(clean(ast))
        # Insets need the same label/caption directives as mainline tables.
        # Leave uncaptioned embedded tables in their existing pipe-table form.
        project_tables(ast, declared_only=True)
        retain_authored_heading_ids(ast)
        return pandoc(json.dumps(ast), 'json', 'markdown-smart-tex_math_dollars+tex_math_single_backslash-multiline_tables-grid_tables-simple_tables+pipe_tables-auto_identifiers', '--markdown-headings=atx')
    text = re.sub(r'\\magevalue\{([^}]+)\}', lambda m: token('{{' + m[1] + '}}'), text)
    text = re.sub(r'\\(?:autoref|cref)\{([^}]+)\}', lambda m: token('[ref:' + m[1] + ']'), text)
    text = re.sub(r'\\cite[pt]\{([^}]+)\}', lambda m: token('[cite: ' + m[1].replace(',', ';') + ']'), text)
    # MAGE in Motion's episode conclusions remain ordinary emphasized paragraphs in
    # web/EPUB, with the same label and content as the native print command.
    while r'\engineeringlesson{' in text:
        start = text.index(r'\engineeringlesson{')
        body = argument(text[start:], r'\engineeringlesson')
        full = r'\engineeringlesson{' + body + '}'
        text = text[:start] + r'\emph{Lesson: ' + body + '}' + text[start + len(full):]
    footnotes = {}
    while r'\magefootnote{' in text:
        start = text.index(r'\magefootnote{')
        key = argument(text[start:], r'\magefootnote')
        prefix = r'\magefootnote{' + key + '}'
        body = argument(text[start:], prefix)
        full = prefix + '{' + body + '}'
        footnotes[key] = md(body)
        text = text[:start] + token('[^' + key + ']') + text[start + len(full):]
    while r'\mageaside{' in text:
        start = text.index(r'\mageaside{')
        body = argument(text[start:], r'\mageaside')
        full = r'\mageaside{' + body + '}'
        text = text[:start] + token('[note: ' + md(body) + ']') + text[start + len(full):]
    text = re.sub(r'^% (<!--.*?-->)$', lambda m: '\n\n' + token(m[1]) + '\n\n', text, flags=re.M)
    text = re.sub(r'\\magevalue\{([^}]+)\}', lambda m: token('{{' + m[1] + '}}'), text)
    text = text.replace(r'\magerule{}', token('<!-- coda-rule -->'))
    def equation(match):
        # Web/IR directives occupy one line. Native display equations may span
        # several; preserve TeX row breaks while folding source line whitespace.
        latex = re.sub(r'\s*\n\s*', ' ', match[1].strip()).replace(r'\$', '$')
        return '\n\n' + token('<!-- eq: ' + latex + ' -->') + '\n\n'
    text = re.sub(r'\\\[(.*?)\\\]', equation, text, flags=re.S)
    text = re.sub(r'\\(?:autoref|cref)\{([^}]+)\}', lambda m: token('[ref:' + m[1] + ']'), text)
    text = re.sub(r'\\cite[pt]\{([^}]+)\}', lambda m: token('[cite: ' + m[1].replace(',', ';') + ']'), text)
    assets = {a['pdf']:a['source'].removeprefix('book/') for a in json.loads(source.with_suffix('.assets.json').read_text())}
    def figure(match):
        content = match[0]
        path = re.search(r'\\includegraphics\[[^]]*\]\{([^}]+)\}', content)[1]
        caption = md(argument(content, r'\caption'))
        short = re.search(r'\\caption\[([^]]+)\]', content)
        if short: caption += ' [short: ' + md(short[1]) + ']'
        label = argument(content, r'\label') if r'\label{' in content else None
        return '\n\n' + token(('<!-- label: ' + label + ' -->\n' if label else '') + '<!-- figure: ' + assets[path] + ' | ' + caption + ' -->') + '\n\n'
    text = re.sub(r'\\begin\{figure\}.*?\\end\{figure\}', figure, text, flags=re.S)
    def box(match):
        content = match[0]
        kind = argument(content, r'\begin{bookbox}')
        prefix = r'\begin{bookbox}{' + kind + '}'
        heading = argument(content, prefix)
        opening = prefix + '{' + heading + '}'
        label = argument(content, r'\label')
        body = content[len(opening):].replace(r'\label{' + label + '}', '', 1).removesuffix(r'\end{bookbox}')
        quote = '#### ' + (box_prefixes.pop(0) if box_prefixes else '') + md(heading) + ' {#' + label + '}\n\n' + md(body)
        quote = restore_tokens(quote)
        return '\n\n' + token('\n'.join('> ' + line if line else '>' for line in quote.splitlines())) + '\n\n'
    text = re.sub(r'\\begin\{bookbox\}.*?\\end\{bookbox\}', box, text, flags=re.S)
    # Remove presentation-only table groups without editing literal examples.
    # A class's closing brace inside verbatim is content, not a TeX group.
    text = re.sub(
        r'(\\begin\{verbatim\}.*?\\end\{verbatim\})|(\{\\footnotesize\n)|(\n\}\n)',
        lambda m: m[1] if m[1] is not None else ('' if m[2] else '\n'),
        text, flags=re.S,
    )
    # Pandoc's LaTeX reader treats leading numeric text in ragged p columns as
    # a dimension argument. Protect cell contents before its table parser.
    text = re.sub(r'(?<=& )([0-9][0-9,.]*)', lambda m: token(m[1]), text)
    text = re.sub(r'\\endfirsthead.*?\\endhead', lambda m: r'\endhead', text, flags=re.S)
    guard_native(text)
    ast = json.loads(pandoc(text, 'latex', 'json'))
    def reject_raw(value):
        if isinstance(value, dict):
            if value.get('t') in ('RawInline', 'RawBlock') and value.get('c', ['', ''])[1].strip() in {r'\arraybackslash', r'\noalign{}', r'\endhead', r'\endlastfoot', r'\endfirsthead', r'\toprule', r'\midrule', r'\bottomrule', r'\raggedleft', r'\raggedright', r'\centering'}:
                value['c'] = ['html', '']
                return
            if value.get('t') in ('RawInline', 'RawBlock'):
                raise ValueError('Unsupported LaTeX in compatibility projection: ' + repr(value))
            for child in value.values(): reject_raw(child)
        elif isinstance(value, list):
            for child in value: reject_raw(child)
    reject_raw(ast)
    ast = strip_noops(ast)
    if synthetic_chapter: ast['blocks'].pop(0)
    def restore_code(value):
        if isinstance(value, dict):
            if value.get('t') == 'CodeBlock': value['c'][0][1] = [code_languages.pop(0) if code_languages else 'text']
            for child in value.values(): restore_code(child)
        elif isinstance(value, list):
            for child in value: restore_code(child)
    restore_code(ast)
    project_tables(ast)
    for block in ast['blocks']:
        if block['t'] == 'BulletList':
            for item in block['c']:
                for part in item:
                    if part['t'] == 'Para': part['t'] = 'Plain'
    retain_authored_heading_ids(ast)
    result = pandoc(json.dumps(ast), 'json', 'markdown-smart-tex_math_dollars+tex_math_single_backslash-auto_identifiers', '--markdown-headings=atx')
    if footnotes:
        result += '\n\n' + '\n\n'.join('[^' + k + ']: ' + v for k, v in footnotes.items())
    # Resolve nested placeholders introduced by captions, boxes, and footnotes.
    result = restore_tokens(result)
    result = result.replace('%7B%7Bproduct_url%7D%7D', '{{product_url}}')
    for label in auto_headings:
        result = result.replace(' {#' + label + '}', '')
    notice = '<!-- GENERATED from ' + str(source.relative_to(ROOT)) + '; edit the LaTeX source, then run tools/mage_latex.py sync. -->\n\n'
    output.write_text(notice + result + '\n')



MANIFEST = ROOT / 'book/latex/native-sources.json'


def author_sources():
    """Discover active authored projections, excluding retired appendix sources.

    The old native registry rows are still synchronized for catalogue/research use;
    their existence does not select them for publication or a fresh migration.
    """
    directories = [*bb._PART_DIRS.values(), 'backmatter']
    sources = [p for directory in directories for p in sorted((ROOT / 'book' / directory).glob('*.md'))]
    for spec in bb._PUBLISHED_APPENDICES:
        for stem in ('_opening', *(stem for stem, _title in spec['pages'])):
            source = ROOT / 'book' / spec['directory'] / f'{stem}.md'
            if source.is_file():
                sources.append(source)
    return sources


def migrate_all():
    records = []
    previous = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {'version': 1, 'sources': []}
    for source in author_sources():
        relative = source.relative_to(ROOT / 'book')
        destination = ROOT / 'book/latex/sources' / relative.with_suffix('.tex')
        migrate(source, destination, driver_enabled=False)
        records.append({'source': str(destination.relative_to(ROOT)), 'projection': str(source.relative_to(ROOT)),
                        'publication_status': 'published'})
        print('Migrated', relative, flush=True)
    active = {record['source'] for record in records}
    for record in previous['sources']:
        if record['source'] not in active:
            records.append(dict(record, publication_status='retired',
                                retirement_reason='Retained research/catalogue source; outside the current publication selection.'))
    MANIFEST.write_text(json.dumps({'version': 1, 'sources': records}, indent=2) + '\n')


def sync(check=False):
    from mage_practice_map import generate
    from latex_build import plain_table_bodies
    generate(check=check)
    manifest = json.loads(MANIFEST.read_text())
    stale = []
    renderer_version = subprocess.check_output(['pandoc', '--version'], text=True).splitlines()[0]
    engine_hash = hashlib.sha256((renderer_version + ''.join(inspect.getsource(function) for function in (pandoc, argument, guard_native, strip_noops, compatibility, plain_table_bodies))).encode()).hexdigest()
    for record in manifest['sources']:
        source, projection = ROOT / record['source'], ROOT / record['projection']
        # The generated provenance header includes the paths. A rename must
        # invalidate reuse even when the manuscript and asset bytes are identical.
        identity = (record['source'] + '\n' + record['projection'] + '\n').encode()
        source_hash = hashlib.sha256(identity + source.read_bytes() + source.with_suffix('.assets.json').read_bytes()).hexdigest()
        projection_hash = hashlib.sha256(projection.read_bytes()).hexdigest() if projection.exists() else None
        if manifest.get('engine_hash') == engine_hash and record.get('source_hash') == source_hash and record.get('projection_hash') == projection_hash:
            continue
        with tempfile.TemporaryDirectory(prefix='mage-projection-') as directory:
            target = Path(directory) / 'projection.md'
            compatibility(source, target)
            data = target.read_bytes()
        if not projection.exists() or projection.read_bytes() != data:
            stale.append(record['projection'])
            if not check: projection.write_bytes(data)
        if not check:
            record['source_hash'] = source_hash
            record['projection_hash'] = hashlib.sha256(data).hexdigest()
    if not check:
        manifest['engine_hash'] = engine_hash
        manifest['renderer_version'] = renderer_version
        MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')
    if check and stale: raise SystemExit('Stale native-LaTeX projections:\n' + '\n'.join(stale))
    print(f'MAGE LaTeX: {len(manifest["sources"])} sources checked; {len(stale)} projections ' + ('stale' if check else 'updated'))




def format_box_headings(latex):
    """Retain heading keep-with-next behavior inside boxed prose."""
    def local_box_headings(match):
        value = match[0]
        while (heading := re.search(r'\\(?:sub)*section\*?(?=\{)', value)):
            command = heading[0]
            title = argument(value[heading.start():], command)
            full = command + '{' + title + '}'
            value = value[:heading.start()] + r'\bookboxheading{' + title + '}' + value[heading.start() + len(full):]
        return value
    latex = re.sub(r'\\begin\{(quote|bookbox)\}.*?\\end\{\1\}', local_box_headings, latex, flags=re.S)
    return latex


def apply_print_keep_with_next(text):
    """Honor authored local space requests; ordinary prose remains untouched.

    The HTML-comment directive survives native/Markdown projection, is inert on
    the web, and reserves enough line-height space for a lead-in and next block.
    The `page` request reserves one full text page for a reviewed inset.
    A print-flush-floats marker keeps preceding figures before a new discussion.
    Content stays in the normal reading and tagging sequence.
    """
    def replace(match):
        value = match[1].strip()
        if value == 'page':
            return r'\Needspace{\textheight}'
        if not value.isdecimal() or not 2 <= int(value) <= 20:
            raise ValueError('print-keep-with-next needs 2–20 baseline lines or page')
        return r'\Needspace{' + str(int(value)) + r'\baselineskip}'
    directive = r'(?m)^% <!-- print-keep-with-next: ([^\n]*?) -->[ \t]*$'
    literal = r'(\\begin\{(?:verbatim|Verbatim|lstlisting|minted)\}.*?\\end\{(?:verbatim|Verbatim|lstlisting|minted)\})'
    def apply(part):
        part = re.sub(r'(?m)^% <!-- print-flush-floats -->[ \t]*$',
                      lambda _: r'\FloatBarrier', part)
        return re.sub(directive, replace, part)
    return ''.join(part if i % 2 else apply(part)
                   for i, part in enumerate(re.split(literal, text, flags=re.S)))



def keep_opening_with_heading(latex, heading):
    """Apply an opening space reservation to its heading as well as its prose."""
    pattern = (re.escape(heading) + r'((?:\s|%[^\n]*\n)*?)'
               r'(\\Needspace\{(?:[0-9]+\\baselineskip|\\textheight)\})')
    return re.sub(pattern, lambda m: m[2] + '\n' + heading + m[1], latex, count=1)


def _prepare_record(task):
    index, record = task
    directory = ROOT / record['_build_directory']
    slug = record['slug']
    raw = record['body_md']
    occurrences = {}
    def index_marker(match):
        prefix, directive, term = match.groups()
        kind = 'def' if directive == 'index-def' else 'ex'
        key = (term, kind)
        occurrence = occurrences.get(key, 0)
        occurrences[key] = occurrence + 1
        anchor = record['_index_anchors'][(term, kind, occurrence)]
        # Generated metadata must stay inside the same (possibly nested) inset.
        return match[0] + '\n' + prefix.rstrip() + '\n' + prefix + '<!-- latex-index-anchor: ' + anchor + ' -->'
    raw = re.sub(r'(?m)^((?:[ \t]*>[ \t]*)*)<!-- (index-def|index-example): ([^ >]+) -->', index_marker, raw)
    orientation = ''
    if record.get('is_part_page'):
        part = record['part']
        asset = ROOT / f'book/assets/nav-subway-p{part}.svg'
        asset_pdf = ROOT / f'book/latex/assets/nav-subway-p{part}.pdf'
        render_svg_cached(asset, asset_pdf)
        orientation = r'\chapter*{' + inline(f'Chapter {part}: ' + record['part_title']) + '}\\label{part:' + str(part) + '}\n'
        orientation += r'\phantomsection\label{chapter:' + slug + '}\n'
        orientation += r'\addcontentsline{toc}{chapter}{' + inline(record['chapter_title']) + '}\n'
        orientation += r'\includegraphics[width=\linewidth,alt={Book chapter navigation}]{' + str(asset_pdf.relative_to(ROOT)) + '}\n\\par\\medskip\n'
        orientation += r'\textbf{' + inline(bb._PART_OPENER_QUESTION_LABEL.upper()) + '}\\par\n' + inline(bb._PART_OPENER_QUESTIONS[part]) + '\n\\par\\medskip\n'
        principle = re.search(r'(?m)^<!-- principlebox -->.*?^(>[^\n]*(?:\n>[^\n]*)*)', raw, re.S)
        if principle:
            for anchor in re.findall(r'<!-- latex-index-anchor: ([^ >]+) -->', principle[0]):
                orientation += r'\phantomsection\label{' + anchor + '}\n'
            quote = re.sub(r'^> ?', '', principle[1], flags=re.M)
            title, _, body = quote.partition('\n')
            heading = re.fullmatch(r'#+\s+(.+?)(?:\s+\{#([^}]+)\})?', title)
            if not heading or heading[1] != bb._PART_OPENER_IDEAS_LABEL:
                raise ValueError(f'{slug}: expected {bb._PART_OPENER_IDEAS_LABEL} opener heading')
            if heading[2]:
                orientation += r'\phantomsection\label{' + slug + ':heading:' + heading[2] + '}\n'
            # The final wholly italic paragraph is the opener's formal statement.
            # Keep other Key Ideas paragraphs in ordinary running prose.
            paragraphs = body.strip().rsplit('\n\n', 1)
            closing = re.fullmatch(r'\*([^*]+)\*', paragraphs[-1].strip(), re.S)
            if closing:
                lead = inline(paragraphs[0]) + '\n\n' if len(paragraphs) == 2 else ''
                rendered_body = lead + r'\begin{center}' + '\n' + inline(paragraphs[-1]) + '\n' + r'\end{center}'
            else:
                rendered_body = inline(body)
            orientation += r'\begin{bookbox}{' + inline(bb._PART_OPENER_IDEAS_LABEL) + '}{}\n' + rendered_body + '\n' + r'\end{bookbox}' + '\n'
            raw = raw[:principle.start()] + raw[principle.end():]
        orientation += '\n% mage-orientation-end\n'
    raw = bb.apply_token_passes(raw)
    # Gallery source tags classify examples for the evidence audit. Print the display label.
    raw = re.sub(r'^(#{3,4} +Example +[—–-] +[^\n]+?) +\{(?:other|counter-example)\}[ 	]*$',
                 r'\1', raw, flags=re.MULTILINE)

    raw = re.sub(r'\[\[([^]|]+)(?:\|([^]]+))?\]\]', lambda m: '[' + (m[2] or m[1]) + '](../ABSTRACTIONS.html#' + m[1] + ')', raw)
    raw = re.sub(r'\[\+([^]]+)\+\]', r'*\1*', raw)
    md_source = directory / (slug + '.md')
    tex_source = directory / (slug + '.tex')
    md_source.write_text('<!-- chapter-title: ' + record['chapter_title'] + ' -->\n\n# ' + record['chapter_title'] + '\n\n' + raw)
    migrate(md_source, tex_source, driver_enabled=False)
    latex = tex_source.read_text().replace('█', r'\rule{.5em}{.8em}').replace('░', r'\textcolor{gray}{\rule{.5em}{.8em}}').replace(r'\item[$\square$]', r'\item[{\fbox{\rule{0pt}{.45em}\hspace{.45em}}}]')
    def code_size(match):
        longest = max(map(len, match[1].splitlines()), default=0)
        size = r'\fontsize{8.5}{10.5}\selectfont' if longest > 96 else (r'\fontsize{9}{11}\selectfont' if longest > 88 else r'\footnotesize')
        listing = '{' + size + '\n' + match[0] + '\n}'
        # These compact blueprint listings describe one atomic operation or
        # construction. Keep their predicates and effects on the same page.
        if slug in {'appendix-a-remediation-computation-graph',
                    'appendix-a-job-ownership-and-recovery',
                    'appendix-a-resource-models-and-execution-design'}:
            listing = '\\begin{samepage}\n' + listing + '\n\\end{samepage}'
        return listing
    latex = re.sub(r'\\begin\{verbatim\}(.*?)\\end\{verbatim\}', code_size, latex, flags=re.S)
    latex = format_box_headings(latex)
    def concise_caption(match):
        body = argument(match[0], r'\caption')
        plain = pandoc(body, 'latex', 'plain')
        short = bb._derive_short(plain)
        return r'\caption[' + inline(short) + ']{' + body + '}'
    latex = re.sub(r'\\caption\{(?:[^{}]|\{[^{}]*\})*\}', concise_caption, latex)
    def accessible_figure(match):
        content = match[0]
        caption = pandoc(argument(content, r'\caption'), 'latex', 'plain')
        from mage_cover import _text
        label = re.search(r'\\label\{([^}]+)\}', content)
        height = FIGURE_HEIGHT_OVERRIDES_BP.get(label[1] if label else '', FIGURE_HEIGHT_BP)
        return content.replace(r'\includegraphics[', r'\includegraphics[height=' + str(height) + r'bp,keepaspectratio,alt={' + _text(caption) + '},', 1)
    latex = re.sub(r'\\begin\{figure\}.*?\\end\{figure\}', accessible_figure, latex, flags=re.S)

    # Keep the signed closing together and center it in the right half of the text.
    latex = re.sub(r'(?m)^% <!-- letter-signature -->\n+(\S[^\n]*(?:\n[^\n]+)*)',
                   lambda m: (r'\par\addvspace{1.25\baselineskip}\noindent\hfill'
                              r'\begin{minipage}{.5\linewidth}\centering' + '\n' +
                              m[1] + '\n' + r'\end{minipage}\par'), latex)
    latex = apply_print_keep_with_next(latex)

    if record.get('chapter_title') == 'Summary' and record['part'] in {bb._CHAPTER_LABELS[label] for label in
                ('modeling', 'alignment', 'one-problem-many-models', 'theory')}:
        # The block renderer emits each Markdown item as a resumed enumerate.
        # A summary is one uninterrupted numbered list in print and in its tags.
        latex = re.sub(r'\\end\{enumerate\}\s*\\begin\{enumerate\}\s*'
                       r'\\def\\labelenumi\{\\arabic\{enumi\}\.\}\s*'
                       r'\\setcounter\{enumi\}\{\d+\}\s*\\tightlist\s*(?=\\item)',
                       '\n', latex)
        latex = latex.replace(r'\tightlist', r'\setlength{\itemsep}{.45\baselineskip}')
        latex = latex.replace(r'\begin{quote}', r'\begin{bookprinciplerestatement}')
        latex = latex.replace(r'\end{quote}', r'\end{bookprinciplerestatement}')

    # Original artwork can be compact without shrinking native review labels.
    from mage_figure_layout import apply_figure_print_layout, inset_flow_labels, inset_inline_labels
    latex = apply_figure_print_layout(latex)

    # Print-only segmentation preserves native artwork size inside worked insets.
    from mage_inset_print import isolate_inset_figures
    latex = isolate_inset_figures(latex, flow_labels=inset_flow_labels(),
                                  inline_labels=inset_inline_labels())

    from latex_build import (bold_table_headers, layout_selected_table, plain_table_bodies, keep_tables_together,
                             namespace_heading_links, restore_chapter_heading_links)
    latex = bold_table_headers(plain_table_bodies(latex, preserve_labels=frozenset({'docable-evaluation-questions', 'theory-perspectives'})))
    from mage_figure_layout import theory_perspectives_columns
    latex = theory_perspectives_columns(latex)
    latex = layout_selected_table(latex, 'engineering-evaluation-properties',
                                  (.16, .18, .28, .38), row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'engineering-product-and-factory',
                                  (.18, .39, .43), row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'engineering-questions-and-candidate-models',
                                  (.18, .54, .28), row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'phenomena-amplification', (.25, .27, .48),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'stalled-work-diagnosis', (.18, .39, .43),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'governance-mechanism-questions', (.16, .30, .54),
                                  row_gap_bp=0, row_stretch=1)
    latex = layout_selected_table(latex, 'interlude-model-family', (.35, .65),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'engineering-measures', (.26, .74),
                                  row_gap_bp=2, row_stretch=1.05)
    latex = layout_selected_table(latex, 'theory-experimental-comparisons', (.20, .45, .35),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'encoding-fulfillment-correctness',
                                  (.28, .28, .08, .08, .12, .16), row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'docable-evaluation-questions', (.40, .60),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'agentic-engineering-factories', (.15, .35, .50),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'docable-requirements', (.32, .68),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'factory-census-specimens', (.20, .25, .23, .32),
                                  row_gap_bp=0, row_stretch=1)
    latex = layout_selected_table(latex, 'docable-obligation-kinds', (.28, .72),
                                  row_gap_bp=4, row_stretch=1.2)
    latex = layout_selected_table(latex, 'practicing-brownfield-exits', (.18, .40, .42),
                                  row_gap_bp=0, row_stretch=1)
    latex = layout_selected_table(latex, 'practicing-modeling-approaches', (.25, .34, .41),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'practicing-primary-readings', (.23, .43, .34),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'practicing-established-metrics', (.24, .35, .41),
                                  row_gap_bp=3, row_stretch=1.05)
    for model_inventory in ('handbook-deployment-models', 'handbook-mutation-models',
                            'handbook-substitution-models', 'handbook-delegation-models',
                            'handbook-selection-models'):
        latex = layout_selected_table(latex, model_inventory, (.18, .24, .27, .31),
                                      row_gap_bp=3, row_stretch=1.05)
    for model_inventory in ('handbook-computation-models', 'handbook-job-recovery-models',
                            'handbook-resource-models'):
        latex = layout_selected_table(latex, model_inventory, (.20, .40, .40),
                                      row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'handbook-computation-failures', (.23, .37, .40),
                                  row_gap_bp=3, row_stretch=1.05)
    latex = layout_selected_table(latex, 'handbook-job-recovery-failures', (.25, .36, .39),
                                  row_gap_bp=3, row_stretch=1.05)
    # Retain native rules for tagged tables, with clearance on the text sides.
    rule_padding = r'\noalign{\vskip 3pt}'
    rules = {'toprule': r'\hline' + rule_padding,
             'midrule': rule_padding + r'\hline' + rule_padding,
             'bottomrule': rule_padding + r'\hline'}
    latex = re.sub(r'\\(toprule|midrule|bottomrule)(?:\\noalign\{\})?',
                   lambda m: rules[m[1]], latex)
    # This inventory must precede the contract discussion that follows it;
    # a float can otherwise interrupt the new heading and its first paragraph.
    latex = keep_tables_together(latex, in_place_labels=frozenset({
        'handbook-substitution-models', 'docable-evaluation-questions',
        'agentic-engineering-factories', 'factory-census-specimens',
        'handbook-computation-models', 'handbook-job-recovery-models',
        'handbook-resource-models', 'handbook-computation-failures',
        'handbook-job-recovery-failures',
        # Keep the outcome synthesis inside 6.1, before the propositions.
        'mage-outcomes',
        # Introduce the proposition map before P1 and retain P2's comparison in place.
        'mage-propositions', 'modeling-alignment-quadrants',
        'engineering-measures', 'theory-experimental-comparisons',
        # Keep the baseline discussion complete before the metrics table.
        'practicing-primary-readings'}))
    # Headings repeat between chapters; make destination identities unambiguous.
    latex = namespace_heading_links(latex, slug)
    latex = restore_chapter_heading_links(latex, record['_heading_destinations'])
    title = inline(record['chapter_title'])
    source_heading = r'\chapter{' + title + '}'
    section_number = record.get('chapter', 0)
    chapter_letter = re.match(r'Appendix ([A-Z]) [—–-]', record['part_title'])
    part_page = record.get('is_part_page')
    section_page = not (part_page or record.get('is_matter') or record.get('_group_start'))
    if section_page:
        latex = re.sub(r'\\(sub)*section(?=[{*])', lambda m: r'\subsubsection' if m[1] else r'\subsection', latex)
    if part_page:
        heading = ''  # The chapter opener already provides its title and anchor.
        if r'\begin{figure}' in latex:
            # A chapter's organizing figure belongs before its first section.
            latex += '\n' + r'\FloatBarrier' + '\n'
    elif section_page and record['part'] in bb._CHAPTER_LABELS.values() and bb._chap_ref(record):
        # Native sectioning numbers the heading and nests the bookmark under its chapter.
        heading = (r'\setcounter{secnumdepth}{2}\section{' + title + '}'
                   + r'\label{chapter:' + slug + '}')
        latex += '\n' + r'\setcounter{secnumdepth}{0}' + '\n'
        section_number -= 1
    elif section_page and chapter_letter:
        # Appendix titles already include their publication number. A starred
        # heading alone leaves @currentlabel at the preceding numbered heading
        # (or empty in a standalone appendix). Step the real section counter so
        # symbolic references carry A.6/B.3 and a matching hyperlink destination.
        heading = (r'\section*{' + title + '}\n'
                   + r'\refstepcounter{section}\label{chapter:' + slug + '}\n'
                   + r'\addcontentsline{toc}{section}{' + title + '}')
        section_number -= 1
    else:
        prefix = bb._chap_ref(record).lstrip('§') + ' ' if section_page and bb._chap_ref(record) else ''
        command = r'\section*{' if section_page else r'\chapter*{'
        heading = (command + prefix + title + '}\n' + r'\phantomsection\label{chapter:' + slug
                   + '}\n' + r'\addcontentsline{toc}{' + ('section' if section_page else 'chapter') + '}{' + prefix + title + '}')
    # A title immediately followed by a subheading needs room for both and some
    # prose; LaTeX's ordinary keep-with-next can break between stacked headings.
    opening = re.sub(r'^\s*(?:<!--.*?-->\s*)*', '', raw, flags=re.S)
    if section_page and re.match(r'#{2,6}\s', opening):
        heading = r'\Needspace{8\baselineskip}' + '\n' + heading
    if section_page and bb._stem_to_label(slug) == 'one-problem-many-models':
        # Keep the two-paragraph introduction with its section heading.
        heading = r'\Needspace{14\baselineskip}' + '\n' + heading
    if section_page and record['part'] == bb._CHAPTER_LABELS['one-problem-many-models'] and record.get('chapter_title') == 'Summary':
        # Keep the reviewed five-item summary and its chapter transition on one
        # page, instead of stranding the transition's last lines on a new page.
        heading = r'\Needspace{.65\textheight}' + '\n' + heading
    latex = latex.replace(source_heading, heading, 1)
    if section_page:
        latex = keep_opening_with_heading(latex, heading)
    counters = r'\setcounter{chapter}{' + str(record['part'] if isinstance(record['part'], int) else 0) + '}\n'
    counters += r'\renewcommand{\thechapter}{' + (chapter_letter[1] if chapter_letter else r'\arabic{chapter}') + '}\n'
    counters += r'\setcounter{section}{' + str(section_number) + '}\n' + r'\setcounter{subsection}{0}' + '\n'
    if '_figure_start' in record:
        counters += r'\setcounter{figure}{' + str(record['_figure_start']) + r'}\setcounter{table}{' + str(record['_table_start']) + '}' + '\n'
    elif record.get('_group_start'):
        counters += r'\setcounter{figure}{0}\setcounter{table}{0}' + '\n'
    latex = orientation + counters + latex
    latex = re.sub(r'^% <!-- latex-index-anchor: ([^ >]+) -->$', lambda m: r'\phantomsection\label{' + m[1] + '}', latex, flags=re.M)
    latex = re.sub(r'^\\chapter[^\n]+', lambda m: m[0].replace(',', r'\magecomma{}'), latex, flags=re.M)
    if slug == 'about-the-author':
        # The portrait accompanies the biography, rather than occupying a diagram
        # page. Preserve its established size and avoid stranding the short bio.
        latex = latex.replace(FIGURE_HEIGHT_OPTION, r'height=.66\textheight')
    if slug == '0.4-the-books-language':
        # Keep a definition's first and last lines with its explanation. Scope
        # the penalties to the lookup reference; longer entries may still split.
        latex = (r'\begingroup\clubpenalties 1 10000\widowpenalties 1 10000' + '\n' +
                 r'\makeatletter\let\@afterindentfalse\@afterindenttrue\@afterindenttrue\makeatother' + '\n' +
                 latex + '\n' + r'\par\endgroup' + '\n')
    tex_source.write_text(latex)
    print('Prepared native print chapter', slug, flush=True)
    return str(tex_source.relative_to(ROOT))

def native_float_lists(chapters):
    """Printed locators without experimental TOC destination-structure links."""
    entries = {'figure': [], 'longtable': []}
    for chapter in chapters:
        path = ROOT / chapter
        def collect(match):
            content, kind = match[0], match[1] or match[2]
            if kind == 'table': kind = 'longtable'
            if kind == 'bookinlinefigure': kind = 'figure'
            cap = re.search(r'\\caption(?:of\{table\})?(?!\*)(?:\[([^]]*)\])?', content)
            if not cap: return content
            body = argument(content[cap.start():], cap[0])
            # The optional short title is group 1 of the caption match.
            title = cap[1] or inline(bb._derive_short(pandoc(body, 'latex', 'plain')))
            label = argument(content, r'\label') if r'\label{' in content else None
            if label is None:
                label = 'mage-list-' + kind + '-' + str(len(entries[kind]))
                full = cap[0] + '{' + body + '}'
                content = content.replace(full, full + r'\label{' + label + '}', 1)
            entries[kind].append(r'\noindent\ref*{' + label + r'}\quad ' + title + r'\dotfill\pageref*{' + label + r'}\par\smallskip')
            return content
        value = re.sub(r'\\begin\{(figure|bookinlinefigure|longtable|table)\}.*?\\end\{\1\}'
                       r'|\\captionof\{(table)\}.*?\\end\{tabular\}',
                       collect, path.read_text(), flags=re.S)
        path.write_text(value)
    return '\n'.join(r'\chapter*{List of ' + title + '}' + '\n{\\small\n' + '\n'.join(entries[kind]) + '\n}' for kind, title in [('figure','Figures'),('longtable','Tables')])


def native_index(entries, chapters):
    available = {label for chapter in chapters for label in re.findall(r'\\label\{([^}]+)\}', (ROOT / chapter).read_text())}
    order = {Path(chapter).stem: index for index, chapter in enumerate(chapters)}
    rows = [r'\chapter*{Index}\label{mage-index}', r'{\small\raggedright']
    letter = None
    required = set()
    for entry in entries:
        initial = entry['term'][0].upper()
        initial = initial if initial.isalpha() else '#'
        if initial != letter:
            rows.append(r'\par\medskip\textbf{' + (r'\#' if initial == '#' else initial) + r'}\par')
            letter = initial
        term = inline(' '.join(entry['term'].split()))
        if entry.get('kind') == 'curated':
            definition = entry['def'][1]
            examples = [anchor for _, anchor in entry['examples']]
            required.update([definition, *examples])
            rows.append(term + r'\par\quad definition of, \pageref{' + definition + r'}\par')
            if examples:
                rows.append(r'\quad examples of, ' + ', '.join(r'\pageref{' + anchor + '}' for anchor in examples) + r'\par')
        else:
            labels = ['chapter:' + page['slug'] for page in sorted(entry['refs'], key=lambda page: order[page['slug']])]
            required.update(labels)
            rows.append(term + ', ' + ', '.join(r'\pageref{' + label + '}' for label in labels) + r'\par')
    missing = required - available
    if missing: raise RuntimeError('Native index missing locator anchors: ' + repr(sorted(missing)))
    rows.extend(['}', r'\clearpage'])
    return '\n'.join(rows)


def resolve_external_references(chapters):
    """Keep selected references live; resolve external ones from the verified full-book aux."""
    available = {label for chapter in chapters for label in re.findall(r'\\label\{([^}]+)\}', (ROOT / chapter).read_text())}
    aux = ROOT / 'book/latex/build/mage-book.aux'
    external = {}
    if aux.exists():
        for line in aux.read_text().splitlines():
            if not line.startswith(r'\newlabel{'): continue
            key = argument(line, r'\newlabel')
            rest = argument(line, r'\newlabel{' + key + '}')
            fields = []
            while rest.startswith('{'):
                field = argument(rest, '')
                fields.append(field)
                rest = rest[len(field)+2:]
            if len(fields) >= 4:
                # Hyperref uses section*.N for headings below secnumdepth.
                # Their verified aux number is the containing numbered section.
                kind = fields[3].split('.')[0].rstrip('*')
                title = {'figure':'Figure', 'table':'Table', 'chapter':'Chapter', 'section':'Section', 'subsection':'Section', 'subsubsection':'Section'}.get(kind)
                if title and fields[0]: external[key] = title + '~' + fields[0]
    for chapter in chapters:
        path = ROOT / chapter
        def reference(match):
            key = match[1]
            if key in available: return match[0]
            if key not in external:
                raise RuntimeError('Build the full native PDF before excerpts; no verified external reference for ' + key)
            return r'\textit{' + external[key] + '}'
        text = re.sub(r'\\autoref\{([^}]+)\}', reference, path.read_text())
        # An excerpt can name a heading in another chapter, but cannot jump to it.
        # Keep the authored link text (including nested formatting) as a TeX group.
        def heading_link(match):
            return '' if match[1] in external and match[1] not in available else match[0]
        path.write_text(re.sub(r'\\hyperref\[([^\]]+:heading:[^\]]+)\](?=\{)', heading_link, text))


def print_contents(records, selected, external_pages=None, end_entries=()):
    """Build linked, chapter-and-section contents using the printed heading destinations."""
    rows = [r'\chapter*{Contents}', r'{\normalsize\hypersetup{linkcolor=bookink}\setlength{\parindent}{0pt}\setlength{\parskip}{1.6pt}']
    entries = []
    for record in records:
        title = record.get('chapter_title', record['part_title'])
        opener = record.get('is_part_page')
        number = bb._chap_ref(record).lstrip('§') if record['part'] in bb._CHAPTER_LABELS.values() else ''
        if opener:
            title = f"Chapter {record['part']}: {record['part_title']}"
        elif number:
            title = f"{number} {title}"
        section = bool(number or re.match(r'^[A-Z]\.\d', title))
        group = opener or record['slug'] in {spec['slug'] for spec in bb._PUBLISHED_APPENDICES}
        entries.append((title, 'chapter:' + record['slug'], section, group))
    for title, label, indent, grouped in entries + list(end_entries):
        if label == f"chapter:part-{bb._CHAPTER_LABELS['one-problem-many-models']}-intro" and any(r.get('is_part_page') and r['part'] == 1 for r in records):
            rows.append(r'\clearpage\chapter*{Contents (continued)}')
        if label == 'chapter:colophon':
            rows.append(r'\Needspace{3\baselineskip}\smallskip\textbf{Back Matter}\par')
        caption = inline(title)
        if grouped:
            rows.append(r'\Needspace{3\baselineskip}\smallskip')
            caption = r'\textbf{' + caption + '}'
        if label in selected:
            entry = r'\hyperref[' + label + ']{' + caption + r'\dotfill\pageref*{' + label + '}}'
        else:
            entry = caption + r'\dotfill ' + external_pages[label]
        rows.append((r'\hspace*{1.35em}' if indent else '') + entry + r'\par')
    rows.extend(['}', r'\clearpage'])
    return '\n'.join(rows)


def prepare_pdf(slugs=None, name="mage-book"):
    """Compile a resolved native manuscript assembled from canonical TeX sources.

    The established book-record assembly still supplies dynamic catalogue appendices,
    metrics and chapter identities. Its Markdown input is generated by sync().
    """
    import shutil
    import latex_build
    sync(check=True)
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name): raise ValueError('Invalid PDF basename')
    if slugs is not None and name == 'mage-book': raise ValueError('Excerpts require a distinct PDF basename')
    directory = ROOT / 'book/latex/build'
    if name != 'mage-book': directory = directory / name
    directory.mkdir(parents=True, exist_ok=True)
    records = book_ir.book_records(include_appendices=True, for_print=True)
    all_records = records
    index_registry, index_maps = bb._harvest_concept_tags(records)
    index_entries = bb.build_index_entries(records, index_registry)
    # Web/EPUB chapters use URLs; the assembled PDF uses chapter-qualified labels.
    # Harvest authored heading anchors before excerpt selection so links retain
    # their canonical identity across both projections.
    heading_destinations = {
        record['slug'] + '.html#' + anchor: record['slug'] + ':heading:' + anchor
        for record in records
        for anchor in re.findall(r'(?m)^#{2,6} .+?\{#([^}]+)\}\s*$', record['body_md'])
    }
    for record in records:
        record['_heading_destinations'] = heading_destinations
        record['_build_directory'] = str(directory.relative_to(ROOT))
        record['_index_anchors'] = index_maps.get(record['slug'], {})
    if slugs is not None:
        previous = None
        figures = tables = 0
        for record in records:
            if record['part'] != previous:
                figures = tables = 0
            record['_figure_start'], record['_table_start'] = figures, tables
            full_chapter = ROOT / 'book/latex/build' / (record['slug'] + '.tex')
            if not full_chapter.exists():
                raise RuntimeError('Build the full native PDF before excerpts: ' + str(full_chapter))
            full_text = full_chapter.read_text()
            from mage_inset_print import count_print_figures
            figures += count_print_figures(full_text, numbered_only=True)
            # Inline tables use captionof and advance the same counter as table floats.
            table_blocks = re.findall(
                r'\\begin\{(?:longtable|table)\}.*?\\end\{(?:longtable|table)\}'
                r'|\\captionof\{table\}.*?\\end\{tabular\}', full_text, flags=re.S)
            tables += sum(bool(re.search(r'\\caption(?:of\{table\})?(?![a-zA-Z*])', block))
                          for block in table_blocks)
            previous = record['part']
        selected = set(slugs)
        records = [record for record in records if record['slug'] in selected]
        missing = selected - {record['slug'] for record in records}
        if missing: raise ValueError('Unknown print slugs: ' + repr(sorted(missing)))
    previous_part = None
    for record in records:
        record['_group_start'] = record['part'] != previous_part
        previous_part = record['part']
    chapters = []
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as executor:
        chapters = list(executor.map(_prepare_record, enumerate(records)))
    # This pass also supplies stable labels for captions without authored labels.
    # Excerpts need those anchors before resolving references and replacing artwork,
    # even though they do not print the whole book's figure and table lists.
    native_float_lists(chapters)
    if slugs is not None: resolve_external_references(chapters)
    from mage_assets import pool_figures
    pool_figures(chapters, directory)
    bib = (ROOT / 'book/references.bib').read_text()
    bib = re.sub(r'^%.*$', '', bib, flags=re.M)
    (directory / 'references.bib').write_text(bib)
    manifest = json.loads((ROOT / 'book/book-manifest.json').read_text())
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name): raise ValueError('Invalid PDF basename')
    driver = directory / (name + '.tex')
    from mage_cover import cover_tex
    has_bibliography = any(re.search(r'\\cite[pt]\{', (ROOT / chapter).read_text()) for chapter in chapters)
    only_front = name == 'mage-book-00-FrontMatter' and all(record['part'] == 0 for record in records)
    toc_records = all_records if only_front else records
    local_labels = {'chapter:' + record['slug'] for record in records}
    end_entries = []
    external_pages = {}
    if only_front:
        # The standalone front matter reproduces the book's roadmap. Page
        # numbers outside this excerpt come from the completed full edition.
        for line in (ROOT / 'book/latex/build/mage-book.aux').read_text().splitlines():
            match = re.match(r'\\newlabel\{([^}]+)\}\{\{[^}]*\}\{([a-z0-9]+)\}', line)
            if match:
                external_pages[match[1]] = match[2]
    if slugs is None or only_front:
        end_entries.append(('Index', 'mage-index', False, False))
        if slugs is None:
            local_labels.add('mage-index')
    if has_bibliography or only_front:
        end_entries.append(('Bibliography', 'mage-bibliography', False, False))
        if has_bibliography and not only_front:
            local_labels.add('mage-bibliography')
    contents = print_contents(toc_records, local_labels, external_pages, end_entries)
    body = []
    if records[0]['slug'] != '0.0-acknowledgments':
        body.append(contents)
    for idx, (record, chapter) in enumerate(zip(records, chapters)):
        if record['part'] != 0 and (idx == 0 or records[idx-1]['part'] == 0):
            body.append(r'\clearpage\pagenumbering{arabic}')
        body.append(r'\input{' + chapter + '}')
        if record['slug'] == '0.0-acknowledgments':
            body.append(contents)
    if slugs is None:
        body.append(native_index(index_entries, chapters))
    if has_bibliography:
        body.extend([r'\bibliographystyle{book/latex/mageplainnat}',
                     r'\bibliography{' + str(directory.relative_to(ROOT)) + '/references}'])
    driver.write_text(r'''\DocumentMetadata{lang=en-US,pdfversion=2.0,testphase={phase-III,table,math}}
\documentclass[11pt,openany]{book}
\usepackage[mage]{house}
\usepackage[numbers]{natbib}
\usepackage{placeins}
% Match HTML and resolved excerpt references, including sentence-initial uses.
\renewcommand{\sectionautorefname}{Section}
\renewcommand{\subsectionautorefname}{Section}
\renewcommand{\subsubsectionautorefname}{Section}
\setlength{\emergencystretch}{2em}
\renewcommand{\bibsection}{\chapter*{\bibname}\label{mage-bibliography}}
\DeclareRobustCommand{\magecomma}{,}
\newcommand{\mageaside}[1]{\footnote{#1}}
\newcommand{\magefootnote}[2]{\footnote{#2}}
\newcommand{\magerule}[1]{\begin{center}\rule{0.5\linewidth}{0.4pt}\end{center}}
\newcommand{\engineeringlesson}[1]{\par\smallskip\noindent\textit{Lesson: #1}\par\smallskip}
\begin{document}
\pagenumbering{roman}
''' + cover_tex() + '\n'.join(body) + '\n' + r'\end{document}' + '\n')
    return driver


def pdf_sources(driver):
    driver_text = Path(driver).read_text()
    chapters = [ (ROOT / path).read_text() for path in re.findall(r'\\input\{([^}]+)\}', driver_text)]
    database = re.search(r'\\bibliography\{([^}]+)\}', driver_text)
    bibliography = (ROOT / (database[1] + '.bib')).read_text() if database else ''
    return driver_text, chapters, bibliography


def build_pdf():
    import shutil
    import latex_build
    import mage_tikz_review
    import mage_tikz_links
    pool, figure_manifest = mage_tikz_review.compile_candidates()
    driver = prepare_pdf()
    figure_manifest = mage_tikz_review.publication_figures(driver, pool, figure_manifest)
    driver_text, chapter_texts, bibliography = pdf_sources(driver)
    import render_citations
    canonical = {entry['key']: {'type':entry['type'], 'fields':entry['fields']} for entry in render_citations.parse_bib((ROOT / 'book/references.bib').read_text())}
    projected = {entry['key']: {'type':entry['type'], 'fields':entry['fields']} for entry in render_citations.parse_bib(bibliography)}
    if canonical != projected: raise RuntimeError('Native PDF bibliography changes canonical fields or keys')
    expected = {key for rec in book_ir.book_records(include_appendices=True, for_print=True) for key in bb.iter_cite_keys(rec['body_md'])}
    emitted = {key.strip() for text in chapter_texts for group in re.findall(r'\\cite[pt]\{([^}]+)\}', text) for key in group.split(',')}
    if expected != emitted:
        raise RuntimeError(f'Native PDF citation mismatch: missing {sorted(expected-emitted)}; unexpected {sorted(emitted-expected)}')
    pdf = latex_build.compile_tex(driver)
    mage_tikz_links.verify_book(pdf, driver.with_suffix('.aux'), figure_manifest,
                                anchor_prefix='tikz-figure:')
    destination = ROOT / 'book/mage-book.pdf'
    shutil.copy2(pdf, destination)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['migrate', 'compatibility', 'migrate-all', 'sync', 'pdf'])
    parser.add_argument('source', type=Path, nargs='?')
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.command == 'pdf': build_pdf()
    elif args.command == 'migrate-all': migrate_all()
    elif args.command == 'sync': sync(args.check)
    elif args.command == 'migrate': migrate(args.source, args.output)
    else: compatibility(args.source, args.output)
