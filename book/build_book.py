#!/usr/bin/env python3
"""Render the polished book chapters to a small static HTML site.

AUTO-GENERATED OUTPUT: this script emits *.html in this folder; do not hand-edit
the .html (re-run `python3 build_book.py` to regenerate). Stdlib-only.

The book source is a Chapter/section filesystem hierarchy — the directory tree encodes
the ordering so CHAPTER.SECTION is explicit in the path. (Internally the code still calls
the top-level unit "part" — the dirs are `book/partN/` and the record field is `part`,
frozen so no published URL or stem ever moves — but the READER-FACING labels are
"Chapter N" for the 8 top-level units and "§N.M" for the 41 N.M sections; the former
Part level and the former global "Chapter {seq}" ordinal are retired.)

    book/frontmatter/0.4-preface.md            -> Front matter, order 0.4
    book/part1/1.1-the-ada-context.md          -> Chapter 1, §1.1
    book/part1/1.2-the-timeline-and-the-work.md-> Chapter 1, §1.2
    book/part2/2.1-the-printer.md              -> Chapter 2, §2.1
    …
    book/backmatter/5.1-conclusion.md          -> Back matter, order 5.1

The build WALKS this hierarchy, derives the chapter number and section number from each
file's `part<N>/` dir and `<N>.<M>-slug.md` name, and reads the human-readable
`<!-- part-title: … --> <!-- chapter-title: … -->` metadata from the file. It emits one
flat `<slug>.html` per section (Chapter/§section TOC nav on top, prev/next at the bottom),
an `index.html` landing page, and the two hand-authored handbook/practice appendices.
Retired appendix and catalogue helpers remain available to research consumers.

Front matter (part 0) and back matter render without a numbered kicker. The
book's one epigraph is the Conclusion's authored Tennyson opener (the `<!-- epigraph -->`
marker); the per-chapter opener epigraphs were removed. Prose may
reference the shared metrics file (`data/metrics.json`) through `{{token}}` placeholders,
substituted at build time so the headline numbers live in one place.
"""
from __future__ import annotations

import concurrent.futures
import functools
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Callable, NamedTuple

HERE = pathlib.Path(__file__).resolve().parent

# Single source of truth for the book's cover identity AND its build-artifact scope —
# book-manifest.json (also read by catalog.py).
_BOOK_MANIFEST = json.loads((HERE / "book-manifest.json").read_text(encoding="utf-8"))
_PDF_FILENAME = _BOOK_MANIFEST["pdf_filename"]  # single source: the manifest
#: The declared build artifacts, keyed by id. Each carries a `scope`: "published" (CI builds it and
#: the site ships it) or "local-only" (built for the author's review; never built in CI, never
#: uploaded, never served). The manifest's own comments carry the rule and what a local-only scope
#: costs; this module derives the build set from it rather than restating the decision.
_BUILD_ARTIFACTS = {entry["id"]: entry for entry in _BOOK_MANIFEST["build_artifacts"]}

# File-type glyph on the home page's PDF-download button: self-contained inline SVG (the site
# loads nothing off-origin), all-currentColor strokes so it tracks the button's link color in both
# Material schemes. A generic corner-fold page with a small "PDF" wordmark, not a brand logo; the
# layout rides an inline style so the markup is self-contained. SHARED with the Handbook web home
# (`handbook/scripts/build.py`) via the one tracked family asset — the two homes' glyphs were
# verbatim twins, so the asset is the single source and neither can drift.
_DL_ICO_PDF = (HERE.parent / "web-theme" / "glyphs" / "pdf-file.svg").read_text(encoding="utf-8").strip()
# ePub sibling of the PDF glyph: the universal open-book mark, also a shared family asset (the
# Handbook home reads the same file), so the two homes' ePub buttons cannot drift either.
_DL_ICO_EPUB = (HERE.parent / "web-theme" / "glyphs" / "epub-file.svg").read_text(encoding="utf-8").strip()
_EPUB_FILENAME = _PDF_FILENAME[: -len(".pdf")] + ".epub"  # one stem per manifest; per-edition suffix


def _cover_sub(cls: str) -> str:
    """Optional subtitle div for a cover site, from the manifest; empty when the subtitle is blank."""
    s = _BOOK_MANIFEST.get("subtitle", "")
    return f'<div class="{cls}">{html.escape(s)}</div>' if s else ""
ROOT = HERE.parent  # the catalogue root — the appendix reads the entry .md files from here

# Design-token SSOT projection (Umber Monograph) — the stdlib-only projector over
# book-models/design-tokens.json. The web projection's stylesheet segments (:root block, @font-face,
# dark remap) are composed by book/book_mkdocs.py from the same source; here the tokens feed the
# Python-side consumers (cover, mermaid theme) and the PDF path.
sys.path.insert(0, str(ROOT / "book-models"))
import design_tokens as _dtokens  # noqa: E402 — the design-token projector (stdlib-only)
from svg_id_namespace import namespace_svg_ids  # noqa: E402 — shared inlined-SVG id-namespacer
import bookmath  # noqa: E402 — LaTeX-subset → MathML (web) / Typst (print); stdlib-only, fail-loud

_TOKENS = _dtokens.load()
ACCENT = _TOKENS.palette["accent"]  # umber — kept for the few Python-side consumers (cover / mermaid)
COPYRIGHT = f"© {_BOOK_MANIFEST['author']}, {_BOOK_MANIFEST['copyright_years']}"
# Cover "last updated" date. A STABLE constant, bumped intentionally — a per-build date would churn
# the emitted web tree and redden the emit-determinism gate.
LAST_UPDATED = _BOOK_MANIFEST["last_updated"]

# Mermaid diagrams are rendered to STATIC INLINE SVG at BUILD time (see `render_mermaid_svg` below),
# NOT via a client-side runtime. This is why BOTH the web book AND the Typst PDF ship a real vector
# diagram: a PDF pipeline that never ran/awaited a client-side `mermaid.run()` would ship the raw
# ```mermaid source as code text. Build-time SVG kills that whole class (no JS-timing fragility) and is
# consistent with how every other figure in the book is inlined as SVG. The mermaid config forces SVG
# `<text>` labels (htmlLabels:false) so the SVGs carry no `<foreignObject>`, which Typst cannot draw.

# Raw-mermaid-source markers — the control the author asked for. If ANY of these literal substrings
# appears in the rendered PDF text OR in a generated book/*.html code-box body, an un-rendered ```mermaid
# fence shipped (build-time SVG conversion silently failed / was bypassed). These are mermaid DIAGRAM-TYPE
# HEADER keywords + `subgraph`: a mermaid diagram ALWAYS opens with a type header (`flowchart`, `graph`,
# `erDiagram`, …), and these tokens do NOT survive into a rendered diagram's extracted TEXT (a rendered
# SVG carries the NODE LABELS, never the source syntax). Kept as one tuple so the PDF assert and the web
# book-lint share the exact same class.
#   Deliberately NOT included: the edge operator `-->`. It is ambiguous — it appears in legitimate escaped
#   prose and (as `<!-- … -->`) in HTML-comment syntax that can leak into extracted text — so it would
#   false-positive. Every un-rendered diagram still trips a header keyword above, so no detection is lost.
#   Markers are diagram-specific tokens unlikely to occur in running prose. Bare common English words
#   that happen to be mermaid headers (`pie`, `journey`, `gantt`) are omitted — the book uses none of
#   those diagram types, and including them would risk a prose false-positive in the PDF full-text scan.
# Markers of RAW mermaid source (an un-rendered ```mermaid fence leaking into the PDF text). Each must be
# diagram syntax that never occurs in English prose — so `flowchart` carries its direction, because the
# bare word "flowchart" appears legitimately in captions ("Below is a flowchart to guide…") and the loose
# "flowchart " marker false-failed the gate on prose.
MERMAID_SOURCE_MARKERS: tuple[str, ...] = (
    "flowchart TD", "flowchart LR", "flowchart TB", "flowchart RL", "flowchart BT",
    "graph TD", "graph LR", "graph TB", "graph RL", "graph BT",
    "subgraph ", "sequenceDiagram", "stateDiagram", "erDiagram", "classDiagram",
)

# SINGLE SOURCE OF TRUTH for mermaid styling: `assets/mermaid-config.json`, passed to `mmdc -c`. It
# mirrors the former `mermaid.initialize` config (Georgia serif, 20px labels, flowchart/sequence spacing)
# so every diagram renders through one config and all diagrams change together. GOTCHA: sequence diagrams
# IGNORE themeVariables.fontSize, so actor/message/note sizes are set explicitly under `sequence`.
_MERMAID_CONFIG = HERE / "assets" / "mermaid-config.json"
_MERMAID_CACHE = HERE / ".mermaid-svg-cache"   # content-hash → rendered SVG; gitignored build cache
_MMDC = HERE / "node_modules" / ".bin" / "mmdc"
# Puppeteer launch options for mmdc: the GitHub Actions Ubuntu runner (23.10+) has no usable Chromium
# sandbox, so mmdc's headless Chrome must launch with --no-sandbox or the build fails. Harmless locally.
_MMDC_PUPPETEER = HERE / "assets" / "mmdc-puppeteer.json"


_MERMAID_LOCKFILE = HERE / "package-lock.json"        # the npm pin `npm ci` installs mmdc + Chromium from
_MERMAID_NODE_PIN = HERE.parent / ".nvmrc"            # the Node major CI and dev agree on
_RENDERER_FINGERPRINT: str | None = None              # memoized: the toolchain half of the cache key


def _mermaid_renderer_fingerprint() -> str:
    """A digest of every DECLARED input to a mermaid render other than the fence body itself.

    A cache key that covers only the fence source ships a stale diagram the moment anything else in the
    render path moves, and a stale diagram is worse than a slow build. The renderer inputs are:

      - `assets/mermaid-config.json` — theme, fonts, label sizes, per-diagram-type spacing.
      - `assets/mmdc-puppeteer.json` — the browser launch options `mmdc -p` passes through.
      - `package-lock.json` — the exact mermaid-cli / mermaid / Puppeteer tree `npm ci` installs. Mermaid
        measures label text IN the browser to size nodes, so a Chromium or mermaid bump changes diagram
        GEOMETRY, not just styling; the whole locked tree is therefore a render input, not just the
        mermaid packages.
      - `.nvmrc` — the Node major the lockfile is resolved against.
      - `PUPPETEER_EXECUTABLE_PATH` / `CHROME_PATH` — an externally supplied browser replaces the bundled
        Chromium, so its path discriminates the renderer (see `_mermaid_env`). Unset in CI.

    Read once per process: the lockfile is ~115 KB and the key is computed per fence.

    Not covered, and not coverable from here: the CONTENT of an externally supplied browser binary (we
    key on its path, not its version) and a hand-mutated `node_modules`. Both are off the `npm ci` path.
    """
    global _RENDERER_FINGERPRINT
    if _RENDERER_FINGERPRINT is None:
        parts = [p.read_text(encoding="utf-8") if p.is_file() else f"<absent:{p.name}>"
                 for p in (_MERMAID_CONFIG, _MMDC_PUPPETEER, _MERMAID_LOCKFILE, _MERMAID_NODE_PIN)]
        parts.append(os.environ.get("PUPPETEER_EXECUTABLE_PATH")
                     or os.environ.get("CHROME_PATH") or "<bundled-chromium>")
        _RENDERER_FINGERPRINT = hashlib.sha256("\x00".join(parts).encode("utf-8")).hexdigest()
    return _RENDERER_FINGERPRINT


def _mermaid_cache_key(source: str) -> str:
    """The content-hash cache key for a mermaid fence body — `sha256(source + renderer-fingerprint)`. The
    single source of truth for the on-disk `.mermaid-svg-cache/<key>.svg` filename, shared by
    `render_mermaid_svg` (which renders + caches) and the Typst projection's cache-path lookup, so the two
    never disagree. `idscheme-v2` is the scheme marker: bump it when the key's SHAPE changes (v2 folded in
    the renderer fingerprint, so every v1 entry is correctly a miss)."""
    return hashlib.sha256(
        (source.strip() + "\x00" + _mermaid_renderer_fingerprint() + "\x00idscheme-v2").encode("utf-8")
    ).hexdigest()


def render_mermaid_svg(source: str) -> str:
    """Render a ```mermaid fence body to a self-contained inline `<svg>…</svg>` at BUILD time via
    mermaid-cli (`mmdc`, which drives the Puppeteer toolchain). Result is cached by a content hash of
    (source + config) so a rebuild that didn't touch a diagram is instant. Fails LOUD if mmdc is missing
    or a diagram fails to render — a broken diagram must never silently fall back to shipping raw source
    (the whole point of this change is that raw mermaid syntax ships NOWHERE). The returned SVG is width/
    height-stripped (like the other inline figures) so the CSS `pre.mermaid svg { max-width:100% }` rule
    still bounds it, and wrapped in `<pre class="mermaid">` so existing print/screen CSS applies unchanged.
    """
    src = source.strip()
    key = _mermaid_cache_key(src)
    # Give each rendered SVG a UNIQUE root id from its content hash. mmdc defaults to a fixed id="my-svg"
    # (+ chart-title-my-svg / chart-desc-my-svg), so two diagrams on one page collide (duplicate-ID →
    # html-validate FAILs). A per-diagram svgId namespaces the SVG's ids. (The "idscheme-vN" marker in the
    # cache key above invalidates SVGs cached under the old fixed-id scheme; bump it if the scheme changes.)
    svg_id = f"mermaid-{key[:16]}"
    cached = _MERMAID_CACHE / f"{key}.svg"
    if cached.exists():
        svg = cached.read_text(encoding="utf-8")
    else:
        if not _MMDC.exists():
            raise SystemExit(
                f"mermaid-cli (mmdc) not found at {_MMDC} — run `npm install` in book/ "
                "(mermaid fences are rendered to inline SVG at build time)")
        _MERMAID_CACHE.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            inp = pathlib.Path(td) / "diagram.mmd"
            outp = pathlib.Path(td) / "diagram.svg"
            inp.write_text(src + "\n", encoding="utf-8")
            r = subprocess.run(
                [str(_MMDC), "-i", str(inp), "-o", str(outp),
                 "-c", str(_MERMAID_CONFIG), "-p", str(_MMDC_PUPPETEER),
                 "--svgId", svg_id, "-b", "transparent", "--quiet"],
                capture_output=True, text=True,
                env={**_mermaid_env()},
            )
            if r.returncode != 0 or not outp.exists():
                raise SystemExit(
                    f"mmdc failed to render a mermaid diagram (rc={r.returncode}):\n"
                    f"{r.stderr}\n--- source ---\n{src}")
            svg = outp.read_text(encoding="utf-8")
        cached.write_text(svg, encoding="utf-8")

    # Splice only the <svg>…</svg> (drop any XML prolog / doctype), matching the inline-figure pattern.
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg, flags=re.I)
    m = re.search(r"<svg\b.*</svg>", svg, re.S)
    if m:
        svg = m.group(0)
    # Drop the fixed width/height so the CSS max-width rule governs sizing (same as other inline SVGs).
    svg = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
    svg = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
    return f'<pre class="mermaid">{svg}</pre>'


def _mermaid_env() -> dict[str, str]:
    """Environment for the `mmdc` subprocess: inherit the parent env plus a Puppeteer executable-path
    hint if one is set (mmdc's headless Chrome honors PUPPETEER_EXECUTABLE_PATH / CHROME_PATH)."""
    env = dict(os.environ)
    exe = env.get("PUPPETEER_EXECUTABLE_PATH") or env.get("CHROME_PATH")
    if exe:
        env["PUPPETEER_EXECUTABLE_PATH"] = exe
    return env

# Chapter metadata comments — the two title keys plus the `coda` flag. Scoped to these keys (not a generic
# `[a-z-]+`) so the metadata strip never swallows a same-shaped directive comment that belongs in the body: a
# `<!-- figure: … -->`, an `<!-- index-def: … -->`, or an `<!-- index-example: … -->`. A generic key
# pattern here would delete those from `body_md` before the renderer ever saw them. `coda: true` marks an
# in-part UNNUMBERED closing (the Part-IV portable-moves coda): it sorts by filename like a real chapter but
# every number-suppression site skips it, exactly like `is_part_page` — but without the part-opener render.
META_RE = re.compile(r"<!--\s*(part-title|chapter-title|coda|frontmatter-order):\s*(.*?)\s*-->")

# Curated-index annotation tags (book/BUILD.md §6). Placed on their own line at (or just before) the
# concept's defining / exemplifying block. The renderer turns each into a stable anchor on the FOLLOWING
# block; the index generator harvests them into curated concept entries.
INDEX_DEF_RE = re.compile(r"^<!--\s*index-def:\s*([a-z0-9-]+)\s*-->$")
INDEX_EXAMPLE_RE = re.compile(r"^<!--\s*index-example:\s*([a-z0-9-]+)\s*-->$")

# Glossary annotation — like LaTeX `\caption[SHORT]{LONG}`: a term's SHORT definition is pinned at its
# DEFINITION SITE, and the build derives BOTH the first-reference sidenote AND the generated back-Glossary
# (a `<!-- glossary-auto -->` directive) from it, so the two can never drift. `gloss:` emits a sidenote at
# the marker AND feeds the glossary; `gloss-only:` feeds the glossary WITHOUT a sidenote (for a term the
# running prose already defines in full). Single source of truth: the marker.
_GLOSS_RE = re.compile(r"^<!--\s*gloss:\s*(?P<term>.+?)\s*\|\s*(?P<def>.+?)\s*-->$")
_GLOSS_ONLY_RE = re.compile(r"^<!--\s*gloss-only:\s*(?P<term>.+?)\s*\|\s*(?P<def>.+?)\s*-->$")
_GLOSSARY: dict[str, str] = {}  # term -> short def; populated by _collect_glossary before the render loop

# Front-glossary → expansion-site wiring. The glossary page (frontmatter/0.2) is hand-authored `**Term.**`
# prose; this joins each bold term to the concept slug whose canonical `<!-- index-def: -->` anchor the build
# harvested, so the term renders as a link to where the book defines it in full. The (page, anchor) TARGET is
# taken from the harvested concept registry — never hand-written — so it CANNOT drift when a definition site
# moves; only this term→slug join is authored (the glossary's display names differ from the concept slugs,
# e.g. "The Printer"→printer-metaphor, "Skill"→skill-soft-control). A term absent here, or whose slug the book
# never index-def-tagged, stays un-linked (no fabricated target). WEB-ONLY: `_link_glossary_sites` runs on the
# rendered glossary HTML in `build()`, never on `body_md`, so the print/Typst projection is untouched.
# Chapter constants below store the number-free identity LABEL (chapter_identity model); the use sites
# compare a chapter's label (via _stem_to_label) so a renumber updates the match automatically.
GLOSSARY_CHAPTER_LABEL = "the-books-language"
# Apparatus one-pagers — pages that are a self-contained *reference apparatus* (not running prose), meant
# to read as ONE bordered, offset item rather than bleeding visually from the preceding chapter. "How to
# read this book" (its short prose + the whole-book map figure) is the founding member.
# The retired operator dashboard is no longer a published one-pager. The renderer
# frames these in a `.apparatus-page` box (HTML) / a `#block` frame (Typst) — see the CSS
# `.apparatus-page` swap-point block and `_APPARATUS_ONEPAGER_TITLES` in book_typst.py.
_APPARATUS_ONEPAGER_LABELS = {"how-to-read-this-book"}  # chapter members — matched by identity label
_APPARATUS_ONEPAGER_APPENDIX_SLUGS: set[str] = set()  # the two current appendices use ordinary prose layout
# "What This Book Argues" — the six central claims. The renderer wraps its content in an `.argues-page`
# class so the claims list reads as a deliberate front-matter feature (larger body, more air between
# claims, accent numerals) rather than a manuscript page — see the CSS `.argues-page` block.
_WHAT_THIS_BOOK_ARGUES_LABEL = "what-this-book-argues"  # 0.2 — a non-outline identity row
_GLOSS_TERM_SLUGS = {
    # Round-7 glossary trim (42 → 29 headwords): the "Map and territory", "Compounding",
    # "Structured (model)", "Executable source-of-truth", "Middle-range theory", "Long-horizon task",
    # "One-shot Scripting", "Supervised Autonomy", "Loop engineering", "Pattern", "The Model Zoo",
    # "Fidelity Validator", and "Provenance Layer" headwords were deleted or folded. Their concepts keep
    # their PROSE `index-def` homes (e.g. `structured`@3.1, `executable-source-of-truth`@2.3,
    # `map-and-territory`@3.2, `model-as-map`@2.3, `long-horizon-task`@1.1); only the front-of-book
    # HEADWORDS left the glossary, so this display→slug map drops exactly those keys.
    "Model": "model",
    "Engineering": "engineering",
    "Software engineering": "software-engineering",
    "Structured": "structured",
    "Descriptive vs. prescriptive": "descriptive-vs-prescriptive",
    "Modeling Principle": "modeling-principle",
    "Alignment Principle": "alignment-principle",
    "Governance Conversion": "governance-conversion",
    "The Printer": "printer-metaphor",
    "Judgment is the scarce resource": "judgment-is-the-scarce-resource",
    "Churn": "churn",
    "Context Window": "context-window",
    "Foundation model": "foundation-model",
    "Agentic harness": "agentic-harness",
    "Skill": "skill-soft-control",
    "Tool": "tool-deterministic-action",
    "Fleet": "fleet",
    "Reasoning horizon": "reasoning-horizon",
    "Governed Engineering Environment": "governed-environment",
    "Governance Mechanism": "governance-mechanism",
    "Governance mechanisms": "governance-mechanism",
    "Constraint": "constraint",
    "Sensor": "sensor",
    "Validator": "validator",
    "Gate": "gate",
    "Lint": "lint",
    "Hook": "hook-hard-control",
    "Invariant": "invariant",
    "Model drift": "model-drift",
    "Drift Gate": "drift-gate",
    "Traceability": "traceability",
}
# A rendered glossary entry: `<p><strong>Term.</strong> …`. Capture the bold lead (term text + its trailing
# period) so the whole label becomes the link, leaving `<strong>` outside the `<a>`.
_GLOSS_ENTRY_RE = re.compile(r"(<(?:p|li)><strong>)([^<]+?)(\.)(</strong>)")


def _link_glossary_sites(body_html: str, gloss_link_map: "dict[str, tuple[str, str]]") -> str:
    """Wrap each front-glossary bold term in a link to its canonical `index-def` anchor. `gloss_link_map` is
    {slug: (page_slug, anchor_id)} harvested from the book's `index-def` tags (never authored → drift-proof).
    A term with no map entry (unregistered slug, or no `index-def` in prose) is left un-linked. WEB-ONLY."""
    def _wrap(m: "re.Match[str]") -> str:
        term = m.group(2).strip()
        slug = _GLOSS_TERM_SLUGS.get(term)
        site = gloss_link_map.get(slug) if slug else None
        if site is None:
            return m.group(0)  # no registered expansion site — never fabricate a target
        page_slug, anchor = site
        href = html.escape(f"{page_slug}.html#{anchor}", quote=True)
        return (f'{m.group(1)}<a class="gloss-site" href="{href}">'
                f'{m.group(2)}{m.group(3)}</a>{m.group(4)}')
    return _GLOSS_ENTRY_RE.sub(_wrap, body_html)

# SINGLE SOURCE OF TRUTH for the build-time notation vocabulary — every marker-comment keyword the build
# consumes and MUST strip from the reader-visible output. The consuming regexes above/below key their
# keyword off this tuple, AND the notation-leak gate (tests/html.py: check_no_notation_leak) reads it so a
# new notation auto-extends the gate — the two can never drift (CLAUDE.md rule #33: stable-check-reads-SSOT).
# `glossary-auto` is the arg-less generated-glossary directive; the rest take a `:`-delimited argument.
MARKER_KEYWORDS = (
    "print-keep-with-next",  # local PDF spacing; no web structure
    "print-flush-floats",  # local PDF float boundary; no web structure
    # Paired local print boundaries consumed by tools/mage_figure_layout.py.
    # Web and EPUB preserve the ordinary prose/figure sequence and omit the markers.
    "print-columns-start", "print-columns-end",
    # `coda: true` — the metadata flag marking an in-part UNNUMBERED closing (the Part-IV portable-moves
    #   coda). Stripped earlier by META_RE like part-title/chapter-title; kept in the vocabulary so a leaked
    #   `<!-- coda: true -->` is recognised as a marker (not a stray book comment) by the stray-comment gate.
    "coda",
    "part-title", "chapter-title", "figure", "figure-iframe",
    "gloss", "gloss-only", "glossary-auto", "eq", "index-def", "index-example",
    "inset", "data", "label", "table", "point", "section-terms", "web-only",
    # `<!-- part-foreshadows: <spine-id>, <spine-id>, … -->` — a Part opener's declaration of the
    #   argument-spine claim ids it foreshadows (the traceability decorator). An INERT authored
    #   MODEL-METADATA marker, the sibling of `point` / `section-terms`: consumed and stripped,
    #   renders NOTHING (the opener-traceability lint reads it from the source, not the HTML).
    "part-foreshadows",
    # `<!-- slogan: <id> -->` — an author tag declaring that the line it heads is a REGISTERED, stylized
    #   slogan occurrence (a canonical landing or a blunt referential invocation), keyed to the slogan
    #   registry. An INERT authored MODEL-METADATA marker, the sibling of `point` / `section-terms` /
    #   `part-foreshadows`: consumed and stripped, renders NOTHING (the slogan-density lint harvests it
    #   from the source markdown, not the HTML).
    "slogan",
    # ── Appendix-restructure v2 render directives (flag ON only; §13/§14). All four are consumed + stripped
    #    from reader-visible output the same as the rest of the vocabulary, so the notation-leak gate covers
    #    them by construction. `stack-legend` / `brick-grid` EMIT a build-generated block (a linked legend /
    #    a packed brick grid); `note-spread` / `note-fold` are Typst-only keep-together wrappers, inert in HTML.
    "stack-legend", "brick-grid", "note-spread", "note-fold",
    # `<!-- pullquote -->` — arms the NEXT blockquote as a label-less pull-quote (large centered
    #   emphasis, no fill/border box). [INFRA-1], part6-apply-SPEC-260807.md §C-1/§F.
    "pullquote",
    "frontmatter-order",
    "letter-signature",
    # `<!-- coda-rule -->` — EMITS one centered hairline at half the text measure: the typographic pause
    #   before a closing sentence, which then sets in ORDINARY BODY TYPE. Its sibling `pullquote` ARMS the
    #   next block and enlarges it; this marker arms nothing and touches the sentence not at all — the rule
    #   alone says the argument has ended. Half-measure is the deliberate width: full width would read as a
    #   section boundary, a fifth as ornament. Emitter, not armer, so it lives with `stack-legend` /
    #   `brick-grid` in the IR's `_EMITS` table; HTML renders `<hr class="coda-rule">`, Typst a centered
    #   `#line` with more space above than below.
    "coda-rule",
    # `<!-- epigraph -->` — arms the NEXT blockquote as an INLINE chapter epigraph: a visually-modest
    #   italic quotation in the MAIN column with its attribution line beneath (the blockquote's last
    #   paragraph, authored with an em-dash lead) — never the right-rail sidenote the plain-blockquote
    #   inference would produce. Founding use: the Conclusion's Tennyson opener. The Typst emitter
    #   consumes the marker as an inert directive; its plain in-column `#quote` was already correct.
    "epigraph",
    # `<!-- inline-quote -->` — pins the NEXT blockquote to the MAIN reading column as an ordinary
    #   inline quotation (the base blockquote look), overriding the sidenote inference that would float
    #   it into the right rail. For a quote that is part of the argument, not marginalia (founding use:
    #   the Conclusion's central question). Inert in Typst like `epigraph` — print already sets it in-column.
    "inline-quote",
    # `<!-- sidenote -->` — arms the NEXT blockquote as a DECLARED right-rail sidenote (`aside-sidenote`).
    #   The rail-placement principle: nothing floats to the rail by implicit inference — a plain blockquote
    #   with no recognized lead is an ERROR (the `quote-implicit` fallback, gated by the
    #   blockquote-placement lint), so an author who WANTS the rail declares it with this marker. Founding
    #   uses: the two Part-III "A footnote on …" asides. Inert in Typst like `epigraph` — print sets every
    #   blockquote in-column, so rail placement is a web-only routing.
    "sidenote",
    # `<!-- principlebox -->` — arms the NEXT blockquote as a part-opener THESIS box: the green
    #   `thesis-box` panel with a full 4-side frame and, when the block leads with a `### TITLE`
    #   heading, a centered ALLCAPS title-bar reusing the green thesis tokens. Mirrors `pullquote`
    #   (author declaration; classified BEFORE the concept-inset title check so a TITLED box is never
    #   mis-read as a concept-inset). In-prose `> **The … Thesis.**` boxes keep the lead-text path.
    "principlebox",
    # `<!-- box-family: <canonical|inset|model-card|evidence|move> -->` — the explicit box-visual-grammar family
    #   selector (semantic box grammar, box-grammar-IMPL-260823). Armed for the NEXT blockquote; OUTRANKS the
    #   content-based klass inference (concept-inset/thesis) and picks the family's visual treatment (palette +
    #   badge/corner). `<!-- inset-domain: <TAG> -->` (inset family only) carries the upper-right provenance
    #   badge. Both consumed + stripped so they never leak into reader-visible output.
    "box-family", "inset-domain",
    # `<!-- inset-size: small -->` — a Typst-only directive: render the NEXT inset at a smaller body font,
    #   held to one page (non-breakable), for a long deep-dive box. INERT in HTML (no pagination), consumed +
    #   stripped like inset-domain so it never leaks. Applied by the print emitter (book_typst.py).
    "inset-size",
    # `<!-- box-weight: aside|callout|deep-dive -->` — the READING-WEIGHT axis (typography pilot 260908),
    #   independent of BOTH the visual `box-family` and the semantic `inset-domain` badge: family/badge say
    #   what KIND of material the box holds; the weight says how heavily to weight it in the reading path,
    #   legible before reading a word (aside = narrow + outside-edge + prose wraps alongside; callout =
    #   full-width contained secondary; deep-dive = full-width sectional excursion with a DEEP DIVE label).
    #   Armed for the NEXT blockquote, consumed + stripped like box-family. Where a box carries both
    #   `inset-size: small` and a box-weight, the WEIGHT treatment wins (print emitter, book_typst.py).
    "box-weight",
    # `<!-- table-landscape -->` — a Typst-only per-table directive: the Typst emitter drops the NEXT table
    #   onto a flipped/landscape page (a wide matrix that cramps in portrait). INERT in HTML (the pipe table
    #   renders through the ordinary table path; web width relies on CSS overflow), like note-spread: consumed
    #   and stripped so the marker never leaks into reader-visible output.
    "table-landscape",
    # `<!-- case-onepager -->` — arms the NEXT table as a per-case one-pager CARD: HTML wraps it in
    #   `<div class="case-onepager">` (a light left-ruled panel); Typst wraps the table fragment in the
    #   matching card block. Consumed + stripped so the marker never leaks. (per-case-onepager-DESIGN §5.)
    "case-onepager",
    # `<!-- convergence-spread -->` / `<!-- convergence-spread-key -->` / `<!-- convergence-spread-end -->`
    #   — bracket a glyph-matrix + its key so both projections set them as ONE field-guide spread: the matrix
    #   (left) beside its key (right), no page turn between (tables.md author review). The key's Construct
    #   column folds to a small-caps subtitle beneath each pattern name. HTML wraps the pair in a responsive
    #   `.convergence-spread` two-column block; Typst drops them onto one landscape page. Consumed + stripped.
    "convergence-spread", "convergence-spread-key", "convergence-spread-end",
    # `<!-- worked-examples: <construct-key> -->` … `### Example — <Source>` … `<!-- takeaway -->` …
    #   `<!-- worked-examples-end -->` — the GoF "Known Uses" gallery that closes a significant section (2-4
    #   hand-authored mini-cases + a typographically-distinct Takeaway naming the shared abstraction). The
    #   render loop collects the bracketed span and emits ONE `.worked-examples` section (HTML) / titled block
    #   (Typst); the ROSTER projects from the industry-cases matrix, the PROSE stays authored. Consumed +
    #   stripped, so the leak gate covers the three markers by construction. Parser SSOT: book_ir.WEX_*.
    "worked-examples", "worked-examples-end", "takeaway",
    # `<!-- figure-forthcoming (R25b figure wave): <slug> | <caption> | <ASCII spec> -->` — a NEW figure
    #   whose SVG the figure wave has not authored yet. It carries the slug, caption, and ASCII spec forward
    #   for that wave WITHOUT a live `<!-- figure: -->` declaration or a `[ref:]` (either would dangle the
    #   build against a missing asset). An INERT authored placeholder marker, sibling of `part-foreshadows` /
    #   `slogan`: recognized by the stray-comment gate, consumed as a lone comment, renders NOTHING in both
    #   projections. Single-line by construction (a blank line would split it across render blocks). The
    #   figure wave replaces each with a live `label` + `figure` + `[ref:]` once the SVG exists.
    "figure-forthcoming",
)
# `<!-- web-only: <inline markdown> -->` — a line that belongs in the WEB book but NOT the print PDF (e.g.
# a "download the PDF" call-to-action, which would be absurd inside the PDF itself). The HTML build renders
# its argument as an ordinary paragraph; the Typst emitter drops it (the IR records it as an inert DIRECTIVE,
# so the print projection never sees it). One authored line, web-only by construction — no per-slug special
# casing. The mirror-image `<!-- print-only -->` is not needed yet; add it here if a print-only line appears.
_WEB_ONLY_RE = re.compile(r"^<!--\s*web-only:\s*(?P<content>.+?)\s*-->$")
# A comment whose first token is one of the vocabulary keywords — used to peel a marker glued to the head
# of a prose block (placement-robust stripping: an author need not remember a blank line) and, in the gate,
# to recognise a leaked marker regardless of whether it shipped escaped or raw. The trailing boundary
# (`:` or `-->` or end) keeps `glossary-auto` matchable while not matching a prose word that merely starts
# with a keyword. NOTE the `part-title`/`chapter-title` metadata is stripped earlier by META_RE; it is in
# the vocabulary so the gate still treats a leaked one as a leak.
_MARKER_KEYWORD_ALT = "|".join(re.escape(k) for k in MARKER_KEYWORDS)
_MARKER_COMMENT_RE = re.compile(rf"^<!--\s*(?:{_MARKER_KEYWORD_ALT})(?:\s*:|\s*-->)")
# `<!-- inset: <title> -->` heads a fenced code block and lifts it into a titled inset box (a real
# artifact from the system, visually set apart). It is NOT a standalone directive like `figure:` — it
# needs the fence that follows it, so it sits GLUED to the fence (no blank line) inside the same block
# and is peeled by the fenced-code branch, not by `_consume_leading_marker`. In the vocabulary SSOT so
# the notation-leak gate still treats any un-consumed / mis-placed one as a leak.
_INSET_RE = re.compile(r"^<!--\s*inset:\s*(?P<title>.+?)\s*-->$")
# A `<!-- point: <slug> | <text> -->` drain decorator (the induced canonical point of the paragraph it
# heads). Its text is AUTHORED MODEL-METADATA — invisible to the reader, consumed only by the outline
# model — so any body_md scan that reflects READER-VISIBLE prose (the occurrence index) must strip it, or a
# term that appears only in a decorator would spawn a phantom index reference. `_strip_point_decorators`
# below removes them; the outline model reads the point from the IR, never from this scrubbed prose.
_POINT_COMMENT_RE = re.compile(r"^\s*<!--\s*(?:point|section-terms):.*?-->\s*$", re.M)
# ANY HTML comment. After the block-head marker peel has consumed every recognized notation directive
# (figure / label / table / gloss / point / …), a comment still sitting in a prose-like render block is a
# STRAY authoring TODO/note — its leading token is not in the notation vocabulary. Left in, it leaks: raw
# (an invisible HTML comment) into the web page, and as VISIBLE prose into the Typst/PDF projection (which
# has no lone-comment passthrough). Both render paths strip it just before rendering. Non-greedy + DOTALL so
# a MULTI-line authoring note is matched whole. The `stray-book-comment` source lint keeps `.md` clean, so
# after a clean tree this strip has nothing to do — it is the render-time backstop, the lint the front line.
_STRAY_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def _strip_point_decorators(body_md: str) -> str:
    """Remove every `<!-- point: … -->` and `<!-- section-terms: … -->` decorator line from a chapter's
    markdown. Used by the reader-visible prose scans (the occurrence index) so an authored canonical-point or
    section-terms tag never leaks into reader-facing output. Both are AUTHORED MODEL-METADATA (invisible to
    the reader, consumed only by the view-models). The renderer's block loop strips them separately (they
    render nothing); this is the text-scan twin. The name is kept for compatibility — it strips both markers."""
    return _POINT_COMMENT_RE.sub("", body_md)


def _collect_glossary(chapters: list[dict]) -> None:
    """Harvest every `gloss:` / `gloss-only:` marker across all chapter bodies into `_GLOSSARY`. Fails
    loud on a duplicate term (one definition site per term — that IS the single-source-of-truth rule)."""
    _GLOSSARY.clear()
    for c in chapters:
        for line in c["body_md"].splitlines():
            m = _GLOSS_RE.match(line.strip()) or _GLOSS_ONLY_RE.match(line.strip())
            if m:
                term = m.group("term").strip()
                if term in _GLOSSARY:
                    raise SystemExit(f"duplicate glossary definition for '{term}' — one gloss marker per term")
                _GLOSSARY[term] = m.group("def").strip()

# Part number → the source subdirectory that holds its chapters. Front matter is part 0, the
# numbered parts run contiguously 1–8: Engineering precedes the agentic problem,
# Modeling, Alignment, practice, factories, theory, and profession. The top-level
# Conclusion remains unnumbered matter at part 9. Appendix parts follow.
_PART_DIRS = {
    0: "frontmatter",
    1: "part1",
    2: "part2",
    3: "part3",
    4: "part4",
    5: "part5",
    6: "part6",
    7: "part7",
    8: "part8",
    9: "conclusion",   # the top-level Conclusion — an unnumbered MATTER part, parallel to the Preface
    # The back-matter apparatus (Colophon, About-the-Author) is NOT discovered here: it is a synthetic
    # post-appendix tail assembled by `build_backmatter_chapters` (mirrors `build_appendix_chapters`).
}

# The parts rendered as UNNUMBERED matter (no "Chapter N" kicker, own TOC/bookmark group): front matter (0)
# and the top-level Conclusion (9). The synthetic post-appendix back matter sets `is_matter` on its own
# records (its part number is dynamic — above the appendices), so it need not be listed here.
_MATTER_PARTS = frozenset({0, 9})

# Part number → its display title (mirrors the `part-title` metadata; kept here so a part with no
# chapters still names correctly, and so the TOC/index label is authoritative from one place).
_PART_TITLES = {
    0: "Orientation and Reference",
    1: "Engineering",
    2: "The New Engineering Problem",
    3: "Modeling",
    4: "Alignment",
    5: "MAGE in Motion: Engineering Through Models",
    6: "DocAble Among Other Software Factories",
    7: "Model-Based Agentic Engineering",
    8: "The Profession",
    9: "Conclusion",   # the top-level Conclusion — its sole page is titled "Conclusion" too (subtitle dropped 260909), so the header/TOC/divider dedup branches suppress the double print
}

# Chapter identity → its top-level unit number. The ONE place a renumber edits the number a
# `{{chapter:<label>}}` reference resolves to — co-located with `_PART_DIRS`/`_PART_TITLES`, the same
# file a reorg already touches, so a chapter reference edits ONE map, never every prose sentence. A
# label is a frozen identity (assigned once, survives BOTH renumber and retitle), mirroring the
# chapter_identity model's rule; `{{chapter:<label>}}` renders "Chapter N" with the number DERIVED
# here, so a prose reference can never carry a stale number after the chapters are re-ordered. The
# label is frozen (survives the promotion) and now resolves to a numbered part like every other. "One
# Problem, Many Models" was promoted from an unnumbered interlude to Chapter 4 (Engineering Through Models).
_CHAPTER_LABELS: "dict[str, int | float]" = {
    "engineering": 1,
    "problem": 2,
    "modeling": 3,
    "alignment": 4,
    "one-problem-many-models": 5,
    "software-factories": 6,
    "theory": 7,
    "profession": 8,
}


def _assert_chapter_label_parity() -> None:
    """Startup parity check on the label→number map: every label points at a real part, and every
    numbered (non-matter) part carries EXACTLY one label. A renumber that forgets to remap a label —
    or leaves a numbered part unlabelled — fails the first build here, not silently in a reader's copy."""
    for label, n in _CHAPTER_LABELS.items():
        if n not in _PART_TITLES:
            raise SystemExit(f"_CHAPTER_LABELS[{label!r}] = {n} is not a part in _PART_TITLES")
    labelled: "dict[int | float, list[str]]" = {}
    for label, n in _CHAPTER_LABELS.items():
        labelled.setdefault(n, []).append(label)
    for n in (p for p in _PART_TITLES if p not in _MATTER_PARTS):
        got = labelled.get(n, [])
        if len(got) != 1:
            raise SystemExit(f"part {n} ({_PART_TITLES[n]}) must carry exactly one _CHAPTER_LABELS "
                             f"entry, got {got!r}")


_assert_chapter_label_parity()


# Chapter questions advance from engineering problems through representation,
# enforcement, dynamics, production, theory, and professional implications. This
# dictionary is shared by chapter openings, orientation pages, and their checks.
_PART_OPENER_QUESTION_LABEL = "Question this Chapter answers"
_PART_OPENER_IDEAS_LABEL = "Key Ideas"
_PART_OPENER_QUESTIONS = {
    1: "What does it mean to engineer a product?",
    2: "How can we exploit cheap software implementation throughout engineering?",
    3: "What should we abstract from a system, and how should we represent it?",
    4: "How can I enforce the requirements expressed in engineering models?",
    5: "How does MAGE work as systems change?",
    6: "How should we organize software production when agents do much of the implementation?",
    7: "What could model-based agentic engineering become, and how should we pursue it?",
    8: "What becomes of engineering when agents do more of the work?",
}

# Per-Part epigraph map — EMPTY by author's call: the per-Part opener epigraphs (once (quote,
# attribution) pairs rendered at each numbered Part's first chapter) were removed, so `_epigraph_html`
# is a no-op for every Part. The book's ONE epigraph is authored inline: the top-level Conclusion opens
# on a Tennyson quote (*Ulysses*, "Though much is taken, much abides"), placed in its main column by the
# `<!-- epigraph -->` marker (see MARKER_KEYWORDS / `.chapter-epigraph`), not through this map. The map
# and `_epigraph_html` stay as the mechanism should per-Part epigraphs ever return.
_PART_EPIGRAPHS: dict[int, tuple[str, str]] = {}

_PART_CHAP_RE = re.compile(r"^(\d+)\.(\d+)-")

# The stem of a numbered Part's landing-page source (`part<N>/00-part-intro.md`) — the Part title + a
# one-paragraph "what you'll learn". It does NOT match `_PART_CHAP_RE`, so `_discover_chapters` special-cases
# it into a synthetic chapter-0 record (the same shape the appendix front-door uses).
_PART_INTRO_STEM = "00-part-intro"


def _load_metrics() -> dict[str, str]:
    """Read `data/metrics.json` (the single source for the book's headline numbers). Keys prefixed
    with `_` are notes, not tokens; everything else is a `{{key}}` substitution."""
    path = HERE / "data" / "metrics.json"
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {k: str(v) for k, v in raw.items() if not k.startswith("_")}


def _apply_metrics(md: str, metrics: dict[str, str]) -> str:
    """Substitute every `{{token}}` in the chapter prose with its metrics value. An unknown token
    fails loud — a mistyped placeholder should stop the build, not ship `{{typo}}` to the reader."""
    def repl(m: "re.Match[str]") -> str:
        key = m.group(1).strip()
        if key not in metrics:
            raise SystemExit(f"metrics token {{{{{key}}}}} has no value in data/metrics.json")
        return metrics[key]
    return re.sub(r"\{\{\s*([a-z0-9_]+)\s*\}\}", repl, md)


def _load_data_claims() -> dict[str, dict]:
    """Read `data/data-claims.json` — the single source of truth for the book's governed data
    cross-references. Keys prefixed with `_` are notes, not claims. Each claim maps a slug to
    {source, anchor, holds, status, gloss}. Modelled on `_load_metrics` / `data/metrics.json`: the
    `[data: <slug>]` marker resolves against this manifest, and an unknown slug fails the build loud."""
    path = HERE / "data" / "data-claims.json"
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {k: v for k, v in raw.items() if not k.startswith("_")}


_DATA_SOURCE_STEM: "dict[str, str] | None" = None


def _chapter_stem_for(label: str) -> str:
    """A data-claim `source` is a number-free identity LABEL now (chapter_identity model); resolve it to the
    numbered file stem (`the-timeline-and-the-work` -> `6.2-the-timeline-and-the-work`) that keys the build's
    slug->title map and names the built HTML page. A value that is not a bare label (legacy numbered stem)
    passes through unchanged, so a half-migrated field still renders."""
    global _DATA_SOURCE_STEM
    if _DATA_SOURCE_STEM is None:
        import json as _json
        import os as _os
        p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),
                          "book-models", "chapter_identity_declared.json")
        decl = _json.loads(open(p, encoding="utf-8").read())
        _DATA_SOURCE_STEM = {c["label"]: _os.path.basename(c["filename"])[:-3]
                             for c in decl.get("chapters", [])}
    return _DATA_SOURCE_STEM.get(label, label)


_STEM_TO_LABEL: "dict[str, str] | None" = None


def _stem_to_label(stem: str) -> str:
    """The number-free identity LABEL for a chapter's numbered file stem (`0.3-the-books-language` ->
    `the-books-language`), for comparing a chapter against the label-keyed apparatus/glossary constants. A
    non-chapter stem (an appendix slug) has no identity row and passes through unchanged."""
    global _STEM_TO_LABEL
    if _STEM_TO_LABEL is None:
        import json as _json
        import os as _os
        p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),
                          "book-models", "chapter_identity_declared.json")
        decl = _json.loads(open(p, encoding="utf-8").read())
        _STEM_TO_LABEL = {_os.path.basename(c["filename"])[:-3]: c["label"]
                          for c in decl.get("chapters", [])}
    return _STEM_TO_LABEL.get(stem, stem)


def _apply_data_claims(md: str, claims: dict[str, dict], chapter_titles: dict[str, str]) -> str:
    """Substitute every `[data: <slug>]` marker with a footnote-style cross-ref into the chapter that
    reports the datum: "For the data, see [<Chapter Title> →](<source>.html#<anchor>)" — appending
    " (preliminary)" when the claim's status is preliminary or partial. An unknown slug fails the build
    LOUD (like an unknown `{{token}}`) — a rotted reference must stop the build, not ship a dead cross-ref.
    The `chapter_titles` map (slug -> title) is the build's own discovery, so the link text can never
    drift from the source chapter's real title. The claim's `source` is a chapter LABEL, resolved to the
    numbered page stem at build. Emits a markdown link that `inline()` then renders to <a>."""
    def repl(m: "re.Match[str]") -> str:
        slug = m.group(1).strip()
        if slug not in claims:
            raise SystemExit(f"data marker [data: {slug}] has no entry in data/data-claims.json")
        entry = claims[slug]
        source = _chapter_stem_for(entry["source"])
        anchor = entry.get("anchor", "")
        title = chapter_titles.get(source, source)
        href = f"{source}.html" + (f"#{anchor}" if anchor else "")
        prelim = " (preliminary)" if entry.get("status") in ("preliminary", "partial") else ""
        return f"For the data, see [{title} →]({href}){prelim}"
    return re.sub(r"\[data:\s*([a-z0-9-]+)\s*\]", repl, md)


_LABEL_TO_FILENAME: "dict[str, str] | None" = None


def _chapter_filename_for(label: str) -> "str | None":
    """The chapter_identity FILENAME (dir + `N.M-slug.md`) for a frozen identity label, so a `{{sec:}}`
    reference can both form its §N.M locator AND guard against a matter section (a label whose file
    lives in front matter / the interlude / the Conclusion carries no §N.M number). Returns None for an
    unknown label."""
    global _LABEL_TO_FILENAME
    if _LABEL_TO_FILENAME is None:
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "book-models", "chapter_identity_declared.json")
        decl = json.loads(open(p, encoding="utf-8").read())
        _LABEL_TO_FILENAME = {c["label"]: c["filename"] for c in decl.get("chapters", [])}
    return _LABEL_TO_FILENAME.get(label)


_DIR_TO_PART = {d: p for p, d in _PART_DIRS.items()}
# The four reference forms. The optional modifier is ONE alternation with two arms: the two BARE
# modifiers (`titled` / `num`), or the argument-taking `link:<anchor text>`. The arms cannot collide —
# a bare modifier is anchored to the closing braces, and the anchor text excludes `|` and `}` so it can
# neither swallow a following modifier nor run past the token. Anchor text keeps spaces and capitals.
_CHAPTER_REF_RE = re.compile(
    r"\{\{\s*chapter:([a-z][a-z0-9-]*)(?:\|(?:(titled|num)|link:([^|}]+)))?\s*\}\}")
_CHAPTER_NUM_RE = re.compile(r"\{\{\s*chapter:\d+(?:\|[a-z]+)?\s*\}\}")
_SEC_REF_RE = re.compile(r"\{\{\s*sec:([a-z][a-z0-9-]*)\s*\}\}")
# Any `{{chapter:…}}` / `{{sec:…}}` shape at all — the fail-loud residue scan below. The resolving
# regexes above are precise; this one is deliberately loose, so a MALFORMED token (a typo'd modifier,
# an empty `link:`) stops the build instead of shipping literal braces to the reader. The notation-leak
# gate's token scan only knows the colon-less `{{metric}}` shape, so without this a malformed
# colon-namespaced token has no other net.
_CHAPTER_ANY_REF_RE = re.compile(r"\{\{\s*(?:chapter|sec):[^}]*\}\}")


def chapter_page_href(n: "int | float") -> str:
    """The web page a chapter reference LINKS to: the chapter's landing page (`part-N-intro.html`), the
    same target the book-roadmap nav already links each chapter node to. ONE definition of the chapter
    page URL, read by the HTML projection (which emits it verbatim) and matched by
    `_CHAPTER_PAGE_HREF_RE` in the print projection (which maps it back to an in-document Typst label)."""
    return f"part-{int(n)}-intro.html"


#: The inverse of `chapter_page_href` — the join the PRINT projection uses to recognise a chapter link
#: in the shared markdown and re-target it inside the PDF. Imported by `book_typst`, never re-spelled
#: there, so the two projections cannot drift on the chapter-link shape.
_CHAPTER_PAGE_HREF_RE = re.compile(r"^part-(\d+)-intro\.html$")


def _apply_part_refs(md: str) -> str:
    """Resolve the stable-id cross-reference tokens at parse time (so every projection — HTML, Typst
    PDF, EPUB, mkdocs — inherits one resolution):

      * `{{chapter:<label>}}`         → `Chapter N`           (the dominant prose form)
      * `{{chapter:<label>|titled}}`  → `Chapter N (<Title>)` (title from `_PART_TITLES`)
      * `{{chapter:<label>|num}}`     → `N`                   (spans: "Chapters {{a|num}}–{{b|num}}")
      * `{{chapter:<label>|link:T}}`  → `[T](part-N-intro.html)` — a LINKED reference carrying the
        author's own anchor text. The first three forms name a chapter in running prose and stay PLAIN
        TEXT, which is what the ~130 existing uses read as; only this fourth form asks for a link, so a
        reference becomes navigable by opting in, one site at a time.
      * `{{sec:<label>}}`             → `§N.M`                (label from `chapter_identity_declared.json`)

    The link form resolves to an ordinary markdown link, the one inline token EVERY projection already
    renders (HTML `<a>`, ePub, Typst `#link`) — so no projection can silently drop it. The print
    projection re-targets it from the web URL to an in-document label; see `book_typst._inline`.

    A reference names a frozen IDENTITY; the build derives the number from `_CHAPTER_LABELS` (chapters)
    or the chapter-identity file stem (sections). A renumber edits the map/filenames once and every
    reference re-derives — a typed "Chapter 5" / "§6.3" can never silently rot. Fails loud on: a leftover
    `{{part:N}}` (the Part level was retired), a RETIRED numeric `{{chapter:N}}` (write the label), an
    unknown label/modifier, or a label that resolves to matter (front matter / interlude / Conclusion —
    no chapter number / no §N.M), each mirroring the build's other fail-loud unknown-token handling."""
    if re.search(r"\{\{\s*part:\d+\s*\}\}", md):
        raise SystemExit("legacy {{part:N}} marker found — the Part level was retired; "
                         "write {{chapter:<label>}} instead")
    if _CHAPTER_NUM_RE.search(md):
        raise SystemExit("numeric {{chapter:N}} marker found — the numeric chapter token was retired; "
                         "write {{chapter:<label>}} (the number resolves from _CHAPTER_LABELS)")

    def chap(m: "re.Match[str]") -> str:
        label, mod, anchor = m.group(1), m.group(2), m.group(3)
        if label not in _CHAPTER_LABELS:
            raise SystemExit(f"{{{{chapter:{label}}}}} references an unknown chapter label "
                             f"(not in _CHAPTER_LABELS)")
        n = _CHAPTER_LABELS[label]
        if n in _MATTER_PARTS:
            raise SystemExit(f"{{{{chapter:{label}}}}} resolves to matter/interlude part {n}, which "
                             f"carries no chapter number — name it in prose until it is numbered")
        n = int(n)
        if mod == "num":
            return str(n)
        if mod == "titled":
            return f"Chapter {n} ({_PART_TITLES[n]})"
        if anchor is not None:
            text = anchor.strip()
            # A `]` would close the markdown link early and ship a broken half-link; an empty anchor
            # would emit a link with nothing to click. Both stop the build.
            if not text or "]" in text:
                raise SystemExit(f"{{{{chapter:{label}|link:…}}}} needs non-empty anchor text without "
                                 f"']' — got {anchor!r}")
            return f"[{text}]({chapter_page_href(n)})"
        return f"Chapter {n}"

    def sec(m: "re.Match[str]") -> str:
        label = m.group(1)
        fn = _chapter_filename_for(label)
        if fn is None:
            raise SystemExit(f"{{{{sec:{label}}}}} references an unknown chapter-identity label")
        part = _DIR_TO_PART.get(fn.split("/")[0])
        if part is None or part in _MATTER_PARTS:
            raise SystemExit(f"{{{{sec:{label}}}}} resolves to a matter section ({fn}); a §N.M locator "
                             f"is defined only for a numbered chapter")
        cm = _PART_CHAP_RE.match(os.path.basename(fn)[:-3])
        if not cm:
            raise SystemExit(f"{{{{sec:{label}}}}} stem for {fn} does not match N.M- — cannot form §N.M")
        return f"§{cm.group(1)}.{cm.group(2)}"

    md = _SEC_REF_RE.sub(sec, _CHAPTER_REF_RE.sub(chap, md))
    # Residue scan: every well-formed token is gone by now, so anything still matching the loose shape is
    # MALFORMED (a typo'd modifier, an empty `link:`, a stray pipe). Fail here rather than ship literal
    # braces — the same fail-loud posture this function takes on a retired or unknown token.
    leftover = _CHAPTER_ANY_REF_RE.search(md)
    if leftover:
        raise SystemExit(f"malformed cross-reference token {leftover.group(0)!r} — expected "
                         f"{{{{chapter:<label>[|titled|num|link:<text>]}}}} or {{{{sec:<label>}}}}")
    return md


# `{{dt:<key>}}` — derive a design-system NAME from the token SSOT so the colophon's prose (faces, accent)
# follows book-models/design-tokens.json instead of hardcoding "Source Serif 4"/"burnt umber". Colon-namespaced
# like {{part:N}}, so _apply_metrics (which matches [a-z0-9_]+ only, no colon) never touches it. Unknown
# key fails loud — a mistyped face stops the build, never ships {{dt:typo}} to the reader.
_DT_TOKEN_RE = re.compile(r"\{\{\s*dt:([a-z0-9_]+)\s*\}\}")


def _apply_design_tokens(md: str) -> str:
    resolvers = {
        "font_display": lambda: _TOKENS.type["display"]["family"],
        "font_body":    lambda: _TOKENS.type["body"]["family"],
        "font_mono":    lambda: _TOKENS.type["mono"]["family"],
        "accent_name":  lambda: _TOKENS.accent_name,
    }

    def repl(m: "re.Match[str]") -> str:
        key = m.group(1)
        if key not in resolvers:
            raise SystemExit(f"design-token marker {{{{dt:{key}}}}} — unknown key "
                             f"(known: {', '.join(sorted(resolvers))})")
        return resolvers[key]()
    return _DT_TOKEN_RE.sub(repl, md)


# `[gh:<repo-relative-path>]` or `[gh:<path>|<label>]` → a link to the file on GitHub, deriving owner/repo/
# branch from repo-metadata.json (the same SSOT catalog.py + the citation Scholar-meta read). Label defaults
# to the path. Emits a markdown link string that inline() renders to <a>; the offline path-exists guarantee
# is the check_gh_refs gate in catalog.py validate, so this stays a pure string transform (fail-loud on a
# rotted path lives in ONE place — the gate — not duplicated here).
_REPO_META = json.loads(
    (ROOT / "book-models" / "repo-metadata.json").read_text(encoding="utf-8"))
_GH_BLOB_BASE = (f"https://github.com/{_REPO_META['owner']}/{_REPO_META['repo']}"
                 f"/blob/{_REPO_META.get('default_branch', 'main')}")
_GH_MARKER_RE = re.compile(r"\[gh:\s*([^\]|]+?)\s*(?:\|\s*([^\]]*?)\s*)?\]")


def _apply_gh_refs(md: str) -> str:
    def repl(m: "re.Match[str]") -> str:
        path = m.group(1)
        label = (m.group(2) or path).strip()
        return f"[{label}]({_GH_BLOB_BASE}/{path})"
    return _GH_MARKER_RE.sub(repl, md)


def apply_token_passes(md: str, metrics: "dict[str, str] | None" = None) -> str:
    """The book's whole token-resolution chain, in ONE place: metrics `{{token}}`, the stable-id
    `{{chapter:…}}` / `{{sec:…}}` cross-references, `{{dt:…}}` design tokens, `[gh:…]` repo links.
    Every surface that renders authored markdown routes through here — `parse_chapter` (the numbered
    chapters and the back matter), `build_appendix_chapters` (the hand-authored appendices, which
    assemble `body_md` outside the chapter parse chain), and the native-LaTeX build — so one resolver
    serves every projection and no surface can silently resolve a SUBSET of the vocabulary.

    Resolving a subset is the defect this function exists to prevent: the appendix path applied the
    cross-reference pass alone, so `{{chapter:software-factories}}` resolved in appendix prose while
    `{{commits_per_week}}` shipped as literal braces to the published evidence-ledger page — correct
    on the LaTeX surface, unresolved on the web one (261106). Add a pass HERE, never at a caller."""
    return _apply_gh_refs(_apply_design_tokens(_apply_part_refs(
        _apply_metrics(md, _load_metrics() if metrics is None else metrics))))


# ─────────────────────────── Bibliography & citations (references.bib → citations.json → two surfaces) ──
# The bib is the single source of truth; Chicago is rendered ONCE by render_citations.py through Typst and
# committed to book/data/citations.json, which BOTH surfaces consume so they cannot drift. Design:
# book/_design/bibliography-subsystem-260801.md. This module holds the SSOT marker vocabulary (the
# CITE-RESOLVE / CITE-FRESH gates import these), the chapter-scoped numbering pre-pass, and the HTML
# projections (numeric sidebar citations, symbolic editorial notes, per-chapter Works Cited).

# Deployed Pages root — read from the same repo-metadata SSOT catalog.py uses, so the Scholar meta URLs
# (citation_fulltext_html_url / citation_pdf_url) can never drift from the site's real address.
_PAGES_URL = json.loads(
    (ROOT / "book-models" / "repo-metadata.json").read_text(encoding="utf-8"))["pages_url"].rstrip("/")
_PUB_YEAR = (re.match(r"\d{4}", _BOOK_MANIFEST.get("copyright_years", "")) or [""])[0] or "2026"

# The inline citation + note markers — they join the existing inline bracket family (`[ref:]`, `[data:]`,
# `[[…]]`). SSOT for the renderer AND the CITE-RESOLVE gate (which imports these), so the gate can never
# drift from what the build parses. A `[note:]` body must not contain a `]` (the non-greedy stop).
_CITE_MARKER_RE = re.compile(r"\[cite:\s*([^\]]+?)\s*\]")
_CITE_GROUP_RE = re.compile(
    r"(?P<markers>\[cite:[^\]]+\](?:[ \t]*\[cite:[^\]]+\])*)"
    r'''(?P<punct>["'”’]*[.!?]["'”’]*)?''')
_NOTE_MARKER_RE = re.compile(r"\[note:\s*(.+?)\s*\]", re.S)
# Editorial-note glyph cycle: `* † ‡ § ‖ ¶`, then doubled (`** †† …`). DISJOINT from the citation glyph set
# (digits) by construction — the CITE-SYMBOLOGY gate asserts it. `_note_glyph(i)` is 0-indexed.
_NOTE_GLYPHS = ("*", "†", "‡", "§", "‖", "¶")

# Standard-markdown footnotes join the inline bracket family: an inline `[^label]` reference plus a
# line-anchored `[^label]: <definition>`. The definition is pulled OUT of the body flow (it must not render
# as a stray paragraph) and rendered at each reference site as a house editorial note — the same
# `.editorial-note` gutter mark `[note:]` uses, so its symbolic glyph stays DISJOINT from the numeric
# citation marks and a footnote never collides with a citation on the page. N references to one label reuse
# a SINGLE note (define once, like `[cite:]`); the definition text runs through the SAME inline pipeline, so
# a nested `[cite:]` / link / `[[abbr]]` inside a footnote renders. SSOT for the renderer, the Typst twin
# (book_typst imports these), AND the FOOTNOTE-MARKUP sensor (verify_pdf) — so the gate can never drift from
# what the build parses. A definition is its own blank-separated block; a hard-wrapped body spans several
# physical lines, gathered until the next block boundary (blank line / new def / EOF) — see the collector.
_FOOTNOTE_DEF_RE = re.compile(r"^\[\^([A-Za-z0-9._-]+)\]:[ \t]*(.*)$")
_FOOTNOTE_REF_RE = re.compile(r"\[\^([A-Za-z0-9._-]+)\]")


def collect_footnote_defs(md: str) -> "tuple[str, dict[str, str]]":
    """Split a chapter body into `(body_without_definition_lines, {label: definition_md})`. A line matching
    `[^label]: text` STARTS a footnote DEFINITION; since a definition is its own blank-separated block, a
    hard-wrapped body spans several physical lines, so the collector CONSUMES the start line plus every
    following continuation line until the block ends — a blank line, the next `[^…]:` def-start, or EOF —
    and joins them single-spaced into the definition text (continuation lines need no indent). The whole
    definition block is removed from the flow and its text collected for render at the reference site; every
    other line is returned untouched. A repeated definition for one label keeps the last (deterministic; the
    book has none). The SSOT both projections (HTML `md_to_html`, Typst `render_chapter`) call, so they
    cannot disagree on which lines are definitions or on the extracted text. A one-line def has no
    continuation, so this reduces to the single-line behavior."""
    defs: dict[str, str] = {}
    kept: list[str] = []
    lines = md.splitlines()
    i, n = 0, len(lines)
    while i < n:
        m = _FOOTNOTE_DEF_RE.match(lines[i])
        if m:
            pieces = [m.group(2).strip()]
            i += 1
            # Gather continuation lines until the block boundary (blank / next def / EOF). No indent required.
            while i < n and lines[i].strip() != "" and not _FOOTNOTE_DEF_RE.match(lines[i]):
                pieces.append(lines[i].strip())
                i += 1
            defs[m.group(1)] = " ".join(p for p in pieces if p).strip()
        else:
            kept.append(lines[i])
            i += 1
    return "\n".join(kept), defs

# The rendered Chicago strings (per key: note_html / works_cited_html / bib_html / csl), loaded once from
# the committed citations.json. Empty until _load_citations() runs (start of build()).
_CITATIONS: dict[str, dict] = {}
# Per-chapter citation state, set by _number_citations() before a chapter renders and read inside inline()
# — the same module-global pattern the glossary (`_GLOSSARY`) uses to thread chapter state into inline().
# `fn_defs` (label → raw definition markdown) is set per md_to_html call from the body being rendered;
# `fn_marks` (label → (glyph, note_id, n)) and `fn_i` (the footnote glyph counter, own sequence disjoint
# from `note_i`) are RESET per md_to_html call so each render numbers its footnotes from the first glyph.
_CITE_STATE: dict = {"ns": "", "numbers": {}, "order": [], "notes_emitted": set(), "note_i": 0,
                     "fn_defs": {}, "fn_marks": {}, "fn_i": 0}


def _load_citations() -> dict[str, dict]:
    """Read book/data/citations.json (the committed render of references.bib) into `_CITATIONS`. Stdlib
    json only — this keeps catalog.py's clone-and-run promise (the Typst render is a dev/CI-time step; the
    build only ever reads the JSON). A missing file leaves the map empty (a tree with no citations still
    builds); the CITE-FRESH gate is what fails loud on a STALE file."""
    path = HERE / "data" / "citations.json"
    _CITATIONS.clear()
    if path.is_file():
        _CITATIONS.update(json.loads(path.read_text(encoding="utf-8")).get("citations", {}))
    return _CITATIONS


def parse_cite_spec(spec: str) -> list[tuple[str, str | None]]:
    """A `[cite: …]` payload → [(key, locator|None), …]. Multiple works are `;`-separated; an optional
    locator follows a key after the first `,`: `winters2020, 42; gof1994` → [('winters2020','42'),
    ('gof1994', None)]."""
    out: list[tuple[str, str | None]] = []
    for part in spec.split(";"):
        part = part.strip()
        if not part:
            continue
        if "," in part:
            key, loc = part.split(",", 1)
            out.append((key.strip(), loc.strip()))
        else:
            out.append((part, None))
    return out


def iter_cite_keys(text: str) -> list[str]:
    """Every cite key in `text`, in first-appearance document order (repeats included). The SSOT scan the
    numbering pre-pass, the end-of-book Bibliography union, and the CITE-RESOLVE gate all share."""
    keys: list[str] = []
    for m in _CITE_MARKER_RE.finditer(text):
        keys.extend(key for key, _loc in parse_cite_spec(m.group(1)))
    return keys


def _cite_ns(slug: str) -> str:
    """A slug → a citation id namespace (`wc-<ns>-N`), sanitised to the `[a-z0-9-]` an HTML id / CSS
    selector accepts (the chapter slug carries dots: `0.4-preface` → `0-4-preface`)."""
    return re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")


def _number_citations(slug: str, body_md: str, *, end_references: bool = False) -> None:
    """Set `_CITE_STATE` for one chapter: assign each DISTINCT cite key the next integer in first-reference
    order (a repeat reuses its number), and reset the editorial-note counter. Runs before md_to_html so
    inline() can look the numbers up. Citation marks and Works-Cited entries read this one ordering
    (BIB-4 mirror). Web pages use end_references; auxiliary/counting renders retain note-form text."""
    numbers: dict[str, int] = {}
    order: list[str] = []
    for key in iter_cite_keys(body_md):
        if key not in numbers:
            numbers[key] = len(order) + 1
            order.append(key)
    # Footnote state is chapter-authoritative here (parallel to the citation numbering above): collect this
    # chapter's `[^label]:` definitions and reset the glyph state, so the chapter's footnotes number from the
    # first glyph and resolve only against THIS chapter's definitions. md_to_html unions the same set back in
    # (idempotent for the main body; the inherit path for nested/aux renders).
    _stripped, fn_defs = collect_footnote_defs(body_md)
    _CITE_STATE.clear()
    _CITE_STATE.update({"ns": _cite_ns(slug), "numbers": numbers, "order": order,
                        "notes_emitted": set(), "note_i": 0, "end_references": end_references,
                        "locators": {}, "fn_defs": fn_defs, "fn_marks": {}, "fn_i": 0})


def _note_glyph(i: int) -> str:
    """The i-th editorial-note glyph (0-indexed): `* † ‡ § ‖ ¶`, doubled after six (`** †† …`)."""
    return _NOTE_GLYPHS[i % len(_NOTE_GLYPHS)] * (i // len(_NOTE_GLYPHS) + 1)


def _ensure_citations() -> None:
    """Populate `_CITATIONS` if empty — so ANY render path (a per-body float/word-count pass, the IR
    render-fidelity check, a direct md_to_html/inline call) resolves cite markers, not only build(), which
    loads them explicitly. Idempotent; a missing citations.json leaves it empty (CITE-FRESH fails loud)."""
    if not _CITATIONS:
        _load_citations()


def _render_cite_marker(spec: str, deferred_notes: list[str] | None = None) -> str:
    """Render one `[cite: …]` payload → numeric superscript(s) linked to the chapter's Works Cited, each
    with complete references at the page end in the web edition. Auxiliary/counting renders
    retain the note-form strings; end_references suppresses their duplicate inline cards. Fails loud
    on a key absent from citations.json OR unnumbered (a cite outside a numbered chapter) — a dead
    citation must stop the build, like an unknown `{{token}}` / `[data:]`."""
    _ensure_citations()
    ns = _CITE_STATE["ns"]
    numbers = _CITE_STATE["numbers"]
    emitted = _CITE_STATE["notes_emitted"]
    out: list[str] = []
    for key, loc in parse_cite_spec(spec):
        if key not in _CITATIONS:
            raise SystemExit(f"[cite: {key}] names no entry in references.bib / citations.json")
        if key not in numbers:
            # The main chapter loop pre-numbers every key via _number_citations, so this only fires in an
            # AUXILIARY render pass (float collection / word count) whose HTML is discarded — number on
            # demand so those passes never crash. A genuinely unknown key already failed above.
            numbers[key] = len(_CITE_STATE["order"]) + 1
            _CITE_STATE["order"].append(key)
        n = numbers[key]
        label = html.escape(f"citation {n}" + (f", {loc}" if loc else ""), quote=True)
        if loc:
            locators = _CITE_STATE.setdefault("locators", {}).setdefault(key, [])
            if loc not in locators:
                locators.append(loc)
        sup = f'<sup class="cite-ref"><a href="#wc-{ns}-{n}" aria-label="{label}">{n}</a></sup>'
        note = ""
        if key not in emitted and not _CITE_STATE.get("end_references"):
            emitted.add(key)
            loc_txt = f", {html.escape(loc)}" if loc else ""
            note = (f'<span class="cite-note"><span class="cn-mark">{n}.</span> '
                    f'{_CITATIONS[key]["note_html"]}{loc_txt}</span>')
        if deferred_notes is not None:
            if note:
                deferred_notes.append(note)
            out.append(sup)
        else:
            out.append(sup + note)
    return "".join(out)


def _render_note_marker(escaped_text: str) -> str:
    """Render one `[note: …]` → a symbolic superscript (`*†‡§…`) + a right-gutter editorial note. `escaped_text`
    has already passed through inline()'s escaping and formatting. The sup
    carries an aria-label so a screen reader announces "note N", not a bare symbol (decision #3)."""
    i = _CITE_STATE["note_i"]
    _CITE_STATE["note_i"] = i + 1
    ns = _CITE_STATE["ns"]
    glyph = html.escape(_note_glyph(i))
    label = html.escape(f"note {i + 1}", quote=True)
    note_id = f"note-{ns}-{i + 1}"
    # role="doc-noteref" (DPUB-ARIA: a mark referencing a note) and aria-label both belong on the
    # <a>, not the <sup>: axe's aria-allowed-role rejects the link-derived doc-noteref on a generic
    # <sup>, and html-validate rejects aria-label on a generic element (aria-label-misuse). Mirror
    # the citation marker (link the mark to its note) so the role legitimizes the name AND the mark
    # is a real navigable reference to the editorial note it names.
    return (f'<sup class="note-ref"><a href="#{note_id}" role="doc-noteref" aria-label="{label}">{glyph}</a></sup>'
            f'<span class="editorial-note" id="{note_id}"><span class="cn-mark">{glyph}</span> {escaped_text}</span>')


def _render_footnote_marker(label: str) -> str:
    """Render one `[^label]` reference → a house editorial note (symbolic mark + right-gutter note), the same
    `.editorial-note` presentation `[note:]` uses so a footnote's mark never collides with a numeric citation
    on the page. The FIRST reference to a label assigns the next footnote glyph and emits the gutter note —
    its definition text run through the full `inline()` pipeline, so a nested `[cite:]` / link / `[[abbr]]`
    renders; a REPEAT reference reuses that glyph and links to the ONE note (define once, like `[cite:]`).
    Fails loud on a `[^label]` with no `[^label]:` definition — a dead footnote reference must stop the
    build, exactly like an unknown `[cite:]` key."""
    defs = _CITE_STATE["fn_defs"]
    if label not in defs:
        raise SystemExit(f"[^{label}] footnote reference has no matching [^{label}]: definition")
    marks = _CITE_STATE["fn_marks"]
    ns = _CITE_STATE["ns"]
    if label in marks:
        glyph, note_id, n = marks[label]
        aria = html.escape(f"note {n}", quote=True)
        return (f'<sup class="note-ref"><a href="#{note_id}" role="doc-noteref" '
                f'aria-label="{aria}">{html.escape(glyph)}</a></sup>')
    i = _CITE_STATE["fn_i"]
    _CITE_STATE["fn_i"] = i + 1
    n = i + 1
    glyph = _note_glyph(i)
    san = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    note_id = f"note-{ns}-fn-{san}"
    marks[label] = (glyph, note_id, n)
    # Render the definition through the SAME inline pipeline (nested markers resolve). The recursive inline()
    # call has its own stash closures, so it returns finished HTML that this frag embeds.
    inner = inline(defs[label])
    glyph_esc = html.escape(glyph)
    aria = html.escape(f"note {n}", quote=True)
    return (f'<sup class="note-ref"><a href="#{note_id}" role="doc-noteref" aria-label="{aria}">{glyph_esc}</a></sup>'
            f'<span class="editorial-note" id="{note_id}"><span class="cn-mark">{glyph_esc}</span> {inner}</span>')


def works_cited_section() -> str:
    """The current chapter's Works Cited — a numbered list (Chicago notes; decision #1) in first-reference
    order, so entry N is the work cited by superscript N (BIB-4). Empty string when the chapter cites
    nothing. The `<ol>` numbering equals the entry ids (`wc-<ns>-N`) the superscripts link to."""
    order = _CITE_STATE.get("order", [])
    if not order:
        return ""
    ns = _CITE_STATE["ns"]
    def cited_passages(key: str) -> str:
        locators = _CITE_STATE.get("locators", {}).get(key, [])
        if not locators:
            return ""
        return '<span class="cite-locators"> Cited passages: ' + html.escape('; '.join(locators)) + '.</span>'

    items = "".join(
        f'<li id="wc-{ns}-{n}">{_CITATIONS[key]["works_cited_html"]}{cited_passages(key)}</li>'
        for n, key in enumerate(order, 1)
    )
    return (f'<section class="works-cited" aria-labelledby="wc-{ns}-h">'
            f'<h2 id="wc-{ns}-h" class="wc-h">Works Cited</h2>'
            f'<ol class="wc-list">{items}</ol></section>')


def _highwire_reference(csl: dict) -> str:
    """One cited work → Google Scholar's compressed `citation_reference` form
    (`citation_title=…;citation_author=…;citation_publication_date=…`), a repeated `citation_author=` per
    author. Built straight from the key's CSL block — this is what lets Scholar build the citation graph OUT
    of the book (§6, BIB-8)."""
    parts = [f"citation_title={csl.get('title', '')}"]
    for a in csl.get("author", []):
        name = f"{a.get('given', '')} {a.get('family', '')}".strip()
        if name:
            parts.append(f"citation_author={name}")
    if csl.get("year"):
        parts.append(f"citation_publication_date={csl['year']}")
    return ";".join(parts)


def _chapter_head_meta(chapter: dict, cited_keys: list[str]) -> str:
    """The highwire_press `<meta>` block for a chapter page's <head> (§6, BIB-8): the chapter as a book
    section (citation_book_title marks it), the book author + date, the canonical HTML + PDF URLs, and one
    `citation_reference` per work cited on the page. Every content attribute is escaped."""
    def meta(name: str, content: str) -> str:
        return f'<meta name="{name}" content="{html.escape(content, quote=True)}">'
    tags = [
        meta("citation_title", _plain(chapter["chapter_title"])),
        meta("citation_author", _BOOK_MANIFEST["author"]),
        meta("citation_book_title", _BOOK_MANIFEST["title"]),
        meta("citation_publication_date", _PUB_YEAR),
        meta("citation_fulltext_html_url", f"{_PAGES_URL}/book/mage-book/{chapter['slug']}.html"),
        meta("citation_pdf_url", f"{_PAGES_URL}/book/mage-book/{_PDF_FILENAME}"),
    ]
    tags += [meta("citation_reference", _highwire_reference(_CITATIONS[k]["csl"])) for k in cited_keys]
    return "".join(tags)


def _bib_sort_key(key: str) -> tuple[str, str]:
    """Alphabetical bibliography order: by first author's surname, then title (Chicago). A corporate/no-
    author work sorts by title."""
    csl = _CITATIONS[key]["csl"]
    authors = csl.get("author", [])
    fam = (authors[0].get("family", "") if authors else csl.get("title", "")).lower()
    return (fam, csl.get("title", "").lower())


def build_bibliography_page(chapters: list[dict], nav_last: str) -> "tuple[str, str]":
    """The end-of-book Bibliography — the alphabetical union (by author surname) of every work cited across
    all chapters, deduplicated, rendered from the same citations.json strings as the per-chapter Works
    Cited; ordering is the only difference (§5). Also emits one `citation_reference` per entry so Scholar
    gets the whole reference list on one page (§6). Always produced (a tree with no cites yields the
    'no works cited yet' note) so the URL-parity gate's expected page set stays stable.
    Returns `(main_html, head_meta)` — the page body + its Scholar meta, for the web emitter."""
    all_keys = sorted({k for c in chapters for k in iter_cite_keys(c["body_md"])}, key=_bib_sort_key)
    if all_keys:
        items = "".join(f'<li id="bib-{k}">{_CITATIONS[k]["bib_html"]}</li>' for k in all_keys)
        body = f'<ul class="bib-list">{items}</ul>'
    else:
        body = '<p class="bib-empty">No works are cited yet.</p>'
    head_meta = "".join(
        f'<meta name="citation_reference" content="{html.escape(_highwire_reference(_CITATIONS[k]["csl"]), quote=True)}">'
        for k in all_keys)
    provenance = "<!-- GENERATED by book/build_book.py (build_bibliography_page) — DO NOT EDIT. -->"
    header = ('<header class="chap"><div class="kicker">Back Matter</div>'
              '<h1>Bibliography</h1></header>')
    intro = ('<p>Every work cited in this book, in one alphabetical list. Each chapter also carries its own '
             'numbered <em>Works Cited</em>; this is their union.</p>')
    nav_bar = _static_nav_html(
        "Bibliography",
        back_extra=[("« Previous chapter", f"{nav_last}.html", "Previous chapter — back matter")],
    )
    foot = f'<div class="book-foot">{html.escape(COPYRIGHT)}</div>'
    main = (f"{provenance}" + header + intro
            + f'<section class="bibliography" aria-label="Bibliography">{body}</section>' + nav_bar + foot)
    return main, head_meta


def parse_chapter(path: pathlib.Path, part: int, chapter: int, metrics: dict[str, str]) -> dict:
    text = apply_token_passes(path.read_text(encoding="utf-8"), metrics)
    meta = {k: v for k, v in META_RE.findall(text)}
    body = META_RE.sub("", text).strip()
    # Drop the leading H1 (# Chapter …) — we render it from metadata in the header. Skip any leading blank
    # lines AND HTML comments (a `<!-- noqa: book-visual … -->` / directive marker) first, so the title H1
    # is consumed whether it sits at absolute position 0 (the common case) or after a leading metadata
    # comment (the glossary / acknowledgments / scope / lessons / ada-context chapters). Every chapter
    # carries exactly one H1 = its title (conformance sensor), so the first H1 found here is always it.
    lines = body.splitlines()
    idx = 0
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            idx += 1
            continue
        if stripped.startswith("<!--"):
            while idx < len(lines) and "-->" not in lines[idx]:
                idx += 1  # consume a multi-line comment through its close
            idx += 1
            continue
        break
    if idx < len(lines) and lines[idx].startswith("# "):
        del lines[idx]
    return {
        "slug": path.stem,
        "part": part,
        "part_title": meta.get("part-title", _PART_TITLES.get(part, "")),
        "chapter": chapter,
        # An inserted front-matter page need not change any published chapter URL.
        "reading_order": float(meta.get("frontmatter-order", chapter)) if part == 0 else chapter,
        "chapter_title": meta.get("chapter-title", path.stem),
        # Redirect any authored link to a now-dropped (non-flagship) appendix page to the live web entry, so
        # a main-narrative cross-reference to a mechanism the print appendix omits stays resolvable.
        "body_md": _redirect_dropped_appendix_links("\n".join(lines).strip()),
        "is_matter": part in _MATTER_PARTS,  # front matter + the top-level Conclusion — no "Chapter N" kicker
        # An in-part UNNUMBERED coda (`<!-- coda: true -->`): the Part-IV portable-moves closing. It sorts
        # by its `4.6-` filename like a real chapter but every number-suppression site skips it (see the
        # `is_coda` guards at the seq counter, `_chap_ref`, `_index_ref_label`, `num_label`, `chap_num`).
        "is_coda": meta.get("coda", "").strip().lower() == "true",
        # Pull the Mermaid runtime onto this page only if the chapter carries a ```mermaid fence
        # (the Model Zoo chapters reuse the appendix Structure diagrams; other chapters do not).
        "mermaid": "```mermaid" in body,
    }


def _parse_part_intro(path: pathlib.Path, part: int, metrics: dict[str, str]) -> dict:
    """A numbered Part's landing page — a synthetic chapter-0 record built from `part<N>/00-part-intro.md`.
    Reuses `parse_chapter` for the token / design-token / metrics passes, then overrides three things: a UNIQUE
    slug (`part-<N>-intro`; the `00-part-intro` stem is identical across Parts, so `path.stem` would collide),
    `chapter: 0` so it sorts ahead of the Part's real chapters, and `is_part_page` so every number-suppression
    site (the `seq` counter, `_chap_ref`, the H1 `part.chapter` prefix, and the PDF twin) skips it — the Part
    opener shows no `N.0`, mirroring the appendix front-door's chapter-0 page. The title comes from `_PART_TITLES`
    (the single source of a Part's name), so the H1 can never drift from the Part it heads."""
    rec = parse_chapter(path, part, 0, metrics)
    rec["slug"] = f"part-{part}-intro"
    rec["chapter_title"] = _PART_TITLES.get(part, rec["chapter_title"])
    rec["part_title"] = _PART_TITLES.get(part, "")
    rec["is_part_page"] = True
    return rec


def _discover_chapters(metrics: dict[str, str]) -> list[dict]:
    """Walk the Part/Chapter filesystem hierarchy → an ordered list of chapter records. Part number
    and chapter number come from the PATH (the `part<N>/` dir and the `<N>.<M>-slug.md` name); the
    titles come from each file's metadata. Ordered by (part, chapter)."""
    found: list[dict] = []
    for part, subdir in _PART_DIRS.items():
        d = HERE / subdir
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.md")):
            if p.stem == _PART_INTRO_STEM:
                # A numbered Part's landing page. Front matter (0) and the top-level Conclusion (9 — matter)
                # are not numbered Parts, so they carry no landing page even if a stray intro file appears.
                if part not in _MATTER_PARTS:
                    found.append(_parse_part_intro(p, part, metrics))
                continue
            m = _PART_CHAP_RE.match(p.name)
            if not m:
                continue  # not a chapter file (e.g. a stray README)
            file_part, chapter = int(m.group(1)), int(m.group(2))
            # The filename's leading part digit must match its directory's part (catch a misfiled chapter).
            if file_part != part:
                raise SystemExit(
                    f"chapter {p} names part {file_part} but sits in {subdir} (part {part})")
            found.append(parse_chapter(p, part, chapter, metrics))
    found.sort(key=lambda c: (c["part"], c["reading_order"]))
    # Derive the sequential chapter number — single source of truth is the filesystem order over the
    # numbered body Parts (1-8). Front/back matter (is_matter) is unnumbered and skipped. This replaces
    # the old hand-typed "# Chapter N ·" H1 (which the build drops anyway), so a chapter number can never
    # drift again: renumbering is just moving a file.
    seq = 0
    for c in found:
        if not c.get("is_matter") and not c.get("is_part_page") and not c.get("is_coda"):
            seq += 1
            c["seq"] = seq
    # Resolve `[data: <slug>]` cross-ref markers now that every chapter's title is known — the link text
    # is the SOURCE chapter's real title (the build's own discovery), so a cross-ref can never carry a
    # stale title. Runs after discovery (not in parse_chapter) because it needs the whole slug->title map.
    claims = _load_data_claims()
    if claims:
        titles = {c["slug"]: c["chapter_title"] for c in found}
        for c in found:
            c["body_md"] = _apply_data_claims(c["body_md"], claims, titles)
    return found


def _abbr_cite(m: "re.Match[str]") -> str:
    """A `[[slug|text]]` / `[[slug]]` abstraction citation from a catalogue entry → a link into the
    catalogue's rendered abstractions glossary (one level up from book/)."""
    slug = m.group(1).strip()
    text = (m.group(2) or slug).strip()
    return f'<a href="../ABSTRACTIONS.html#{html.escape(slug, quote=True)}">{html.escape(text, quote=False)}</a>'


def inline(s: str) -> str:
    # Intra-word emphasis: `[+X+]` → <em>X</em>. Stashed BEFORE escaping so the emitted <em> survives.
    # The italic `*…*` pass below is word-boundary-only by design and cannot emphasize letters *inside*
    # a word — e.g. the acronym-deriving M / Ag / E in "Model-Based Agentic Engineering" (MAGE).
    em_spans: list[str] = []

    def _stash_em(m: "re.Match[str]") -> str:
        em_spans.append(html.escape(m.group(1), quote=False))
        return f"\x00EM{len(em_spans) - 1}\x00"

    s = re.sub(r"\[\+(.+?)\+\]", _stash_em, s)
    # Inline math: `\( … \)` → server-rendered MathML (native browser math, no JS). Stashed BEFORE
    # html.escape so the emitted `<math>` markup survives, and restored with the other spans below.
    math_spans: list[str] = []

    def _stash_math(m: "re.Match[str]") -> str:
        math_spans.append(bookmath.to_mathml(m.group(1), display=False))
        return f"\x00MATH{len(math_spans) - 1}\x00"

    s = re.sub(r"\\\((.+?)\\\)", _stash_math, s)
    s = html.escape(s, quote=False)
    # Inline code spans (`text`) first — their content is code, so no bold/italic/link pass should
    # run inside them. Stash each span behind a placeholder, run the markdown passes, then restore.
    # This is what lets `MAJOR`, `[]P`, and `Service` render as <code> instead of literal backticks.
    code_spans: list[str] = []

    def _stash(m: "re.Match[str]") -> str:
        code_spans.append(m.group(1))
        return f"\x00CODE{len(code_spans) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash, s)
    # Pandoc escapes literal brackets, including editorial substitutions in
    # quotations. Shield them from link/note syntax, then restore the characters.
    # Code spans above retain their literal backslashes.
    s = re.sub(r"\\([\[\]])", lambda m: f"\x00ESC{ord(m[1])}\x00", s)
    # Abstraction citations (`[[slug|text]]`) → links into the catalogue glossary. After escaping (the
    # brackets survive escaping); before the markdown-link pass so the emitted <a> is left intact.
    s = re.sub(r"\[\[([^\]|]+?)(?:\|([^\]]*))?\]\]", _abbr_cite, s)
    # Inline citation / editorial-note markers render to raw HTML (superscript + gutter note) that the
    # bold/italic passes below must not touch, so stash each behind a placeholder and restore at the end —
    # the same shield the code spans use. Both read the chapter-scoped `_CITE_STATE` set before this block.
    cite_spans: list[str] = []

    def _stash_cite(frag: str) -> str:
        cite_spans.append(frag)
        return f"\x00CITE{len(cite_spans) - 1}\x00"

    def _stash_cite_group(match: "re.Match[str]") -> str:
        # Keep all numeric references and terminal punctuation in the prose before emitting
        # note cards. On narrow screens the cards are blocks; emitting one between a citation
        # and its period would strand that period on a separate line.
        notes: list[str] = []
        marks = _CITE_MARKER_RE.sub(
            lambda m: _render_cite_marker(m.group(1), notes), match.group("markers"))
        return _stash_cite(marks + (match.group("punct") or "") + "".join(notes))

    s = _CITE_GROUP_RE.sub(_stash_cite_group, s)
    # Standard-markdown footnote references `[^label]` → an editorial-note mark + gutter note (definitions
    # were pulled out of the flow by `collect_footnote_defs` in md_to_html and stashed in `_CITE_STATE`).
    # Runs before the markdown-link pass so a `[^label]` is consumed as a footnote, not mis-read as a link.
    s = _FOOTNOTE_REF_RE.sub(lambda m: _stash_cite(_render_footnote_marker(m.group(1))), s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    # Triple emphasis must close its inner element before the outer one.
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold: non-greedy so an inner *italic* span survives (e.g. `**a typed *derived* edge**`); the
    # italic pass below then converts the inner single-asterisk pair. (`[^*]+` used to fail whenever a
    # bold span wrapped an italic one, leaking a literal `**` into the page.)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    # Format the authored note body before shielding its generated wrapper. Citations and code
    # are already stashed, so their contents remain untouched while note emphasis renders.
    s = _NOTE_MARKER_RE.sub(lambda m: _stash_cite(_render_note_marker(m.group(1).strip())), s)
    # Restore the stashed spans. A `[note:]` body can ITSELF contain stashed citation / code / emphasis
    # spans — they are all stashed BEFORE the note pass, so the note's own restored HTML re-introduces
    # their placeholders one level deep. A single restore pass leaves those nested placeholders in place;
    # the null-byte delimiters then vanish in the browser and ship as literal `CITE0` / `CODE0` text (the
    # cite-in-note leak: a `[cite:]` inside a `[note:]` rendered as "…the work that remains CITE0"). Loop
    # until no placeholder remains so nested spans restore fully. Bounded and convergent: nesting is
    # shallow (a note wraps cite/code/em, which wrap nothing further) and `\x00` is used ONLY here.
    for _ in range(8):
        if "\x00" not in s:
            break
        s = re.sub(r"\x00CITE(\d+)\x00", lambda m: cite_spans[int(m.group(1))], s)
        s = re.sub(r"\x00CODE(\d+)\x00", lambda m: f"<code>{code_spans[int(m.group(1))]}</code>", s)
        s = re.sub(r"\x00EM(\d+)\x00", lambda m: f"<em>{em_spans[int(m.group(1))]}</em>", s)
        s = re.sub(r"\x00MATH(\d+)\x00", lambda m: math_spans[int(m.group(1))], s)
        s = re.sub(r"\x00ESC(\d+)\x00", lambda m: chr(int(m[1])), s)
    return s


def _plain(s: str) -> str:
    """Strip the inline-markdown subset to PLAIN text — the sibling of `inline` for ATTRIBUTE / `<title>` /
    aria contexts where element markup is invalid. A code span, bold, italic, or intra-word emphasis loses
    its delimiters; a `[text](href)` / `[[slug|text]]` keeps only its text. So a section title carrying a
    code identifier reaches the browser-tab title / aria label as clean text, never a literal-backtick leak
    — the same way the print PDF renders a code-span title without its fences. The caller still HTML-escapes
    the result for its attribute."""
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\[\+(.+?)\+\]", r"\1", s)
    s = re.sub(r"\\\((.+?)\\\)", lambda m: re.sub(r"[\\{}]|\\text", "", m.group(1)), s)  # inline math → bare symbols
    s = re.sub(r"\[\[([^\]|]+?)(?:\|([^\]]*))?\]\]", lambda m: m.group(2) or m.group(1), s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"\1", s)
    return s


# Figures that break out past the reading column for more visual authority (a modest, bounded breakout
# on web; 100% of the measure in the Typst PDF). Path-keyed so both projections enlarge the same figures.
# Mirrors the same-named set in `book_typst.py` — keep the two in lockstep.
_WIDE_FIGURES = {"assets/research-arc.svg"}


def _figure_block(comment: str) -> str:
    """Render a `<!-- figure: <path> | <caption> -->` directive into a <figure>.

    <path> is relative to book/ (this dir). A `.svg` asset is INLINED (its own <title>/<desc>/
    aria-* survive, and there is no external request that can 404); any other extension is
    wrapped in <img alt="<caption>">. Fails loud if the asset is missing — a broken figure
    directive should stop the build, not ship a silent gap.
    """
    inner = comment[len("<!--"):-len("-->")].strip()
    spec = inner[len("figure:"):].strip()
    if "|" in spec:
        rel, caption = (s.strip() for s in spec.split("|", 1))
    else:
        rel, caption = spec, ""
    asset = HERE / rel
    if not asset.is_file():
        raise SystemExit(f"figure directive: asset not found: {asset}")
    # The author portrait is a PLAIN image, not a numbered float. Emit it WITHOUT the `book-figure`
    # class — so the float-numbering pass skips it (no "Figure N-N" label, no list-of-floats entry) —
    # and WITHOUT a figcaption. The `figure:` pipe field supplies ALT text only (a bare portrait needs
    # no visible caption); `portrait-wrap` still floats it beside the bio.
    if "author-headshot" in rel:
        alt = html.escape((_split_caption_md(caption)[0] if caption else "") or asset.stem, quote=True)
        src = html.escape(rel, quote=True)
        return f'<figure class="plain-image portrait-wrap"><img src="{src}" alt="{alt}"></figure>'
    cap_html = _caption_el("figcaption", caption) if caption else ""
    extra_cls = " book-figure--wide" if rel in _WIDE_FIGURES else ""
    if asset.suffix.lower() == ".svg":
        svg = asset.read_text(encoding="utf-8")
        # Strip an XML prolog / leading comment so only the <svg>…</svg> is spliced inline.
        svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
        m = re.search(r"<svg\b.*</svg>", svg, re.S)
        svg = m.group(0) if m else svg
        # Namespace the figure's internal ids per-asset before splicing, so a node/marker/title id (the
        # connect-grammar gives graph nodes stable ids like "derive-obligations") never collides with a
        # heading slug or a sibling figure on the same page (duplicate-id → the no-dup-id gate FAILs). The
        # SOURCE svg keeps its raw ids (the figure lint + the Typst PDF path read those); only this inlined
        # HTML copy is prefixed.
        svg = namespace_svg_ids(svg, "f-" + re.sub(r"[^a-z0-9]+", "-", asset.stem.lower()).strip("-"))
        # Neutralize the intrinsic width/height so the viewBox drives responsive scaling; CSS caps it.
        svg = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
        svg = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
        return f'<figure class="book-figure{extra_cls}">{svg}{cap_html}</figure>'
    alt = html.escape((_split_caption_md(caption)[0] if caption else "") or asset.stem, quote=True)
    src = html.escape(rel, quote=True)
    return f'<figure class="book-figure{extra_cls}"><img src="{src}" alt="{alt}">{cap_html}</figure>'


def _figure_iframe_block(comment: str) -> str:
    """Render a `<!-- figure-iframe: <path> | <caption> | <a11y-title> -->` directive into a <figure> with
    an <iframe> preview and a through-link. Used to surface a self-contained catalogue figure page (whose
    internal links are book-relative) live and interactive, without inlining its markup — inlining would
    splice another document's styles/scripts and its links resolve only when loaded as its own document.
    The iframe loads the figure from `book/`, so the figure's book-relative links resolve inside it. The
    <iframe> carries a required `title` for accessibility; the caption repeats it visibly with a link out.
    Fails loud if the target page is missing so a mistyped path stops the build."""
    inner = comment[len("<!--"):-len("-->")].strip()
    spec = inner[len("figure-iframe:"):].strip()
    fields = [s.strip() for s in spec.split("|")]
    rel = fields[0] if fields else ""
    caption = fields[1] if len(fields) > 1 else ""
    a11y_title = fields[2] if len(fields) > 2 else caption
    target = HERE / rel
    if not target.is_file():
        raise SystemExit(f"figure-iframe directive: page not found: {target}")
    src = html.escape(rel, quote=True)
    title = html.escape(a11y_title or "Embedded figure", quote=True)
    cap = (f'<figcaption>{inline(caption)} '
           f'<a href="{src}">Open the full-size map ›</a></figcaption>') if caption else ""
    return (
        '<figure class="book-figure catalogue-embed">'
        f'<iframe src="{src}" title="{title}" loading="lazy"></iframe>'
        f"{cap}</figure>"
    )


# Pandoc adds classes to starred native headings, including headings without an ID.
# Keep group 1 as the optional ID: book_symbols shares this parser.
_HEADING_ANCHOR_RE = re.compile(
    r"\s*\{(?:#([A-Za-z0-9_-]+))?((?:\s*\.[A-Za-z][A-Za-z0-9_-]*)*)\}\s*$")


def _heading_anchor(text: str) -> tuple[str, str]:
    """Strip trailing Pandoc heading attributes, retaining any `{#slug}` anchor. Returns (visible_text, id_attr) where
    id_attr is ` id="slug"` (already escaped) or "". The appendix uses this so its per-pattern `<h2>`
    carries a stable id the rewired mechanism-map figure deep-links to."""
    m = _HEADING_ANCHOR_RE.search(text)
    if not m:
        return text, ""
    slug = m.group(1)
    return text[: m.start()].rstrip(), (f' id="{html.escape(slug, quote=True)}"' if slug else "")


def _heading_unnumbered(text: str) -> bool:
    match = _HEADING_ANCHOR_RE.search(text)
    return bool(match and ".unnumbered" in match.group(2).split())


_ROLE_KICKER_RE = re.compile(r"^\s*\[role:\s*([^\]]+?)\s*\]\s*")


def _role_kicker(text: str) -> tuple[str, str]:
    """Split a leading `[role: Name]` kicker off a step heading. Returns (kicker_html, rest) where
    kicker_html is a styled accent `<span class="role-kick">` (or "" if none). The 5.4 staircase uses
    this so each step heading carries the engineer's climbing title — co-coder, QA, HR, org designer,
    architect, director — in the same small-caps accent register as the chapter kicker."""
    m = _ROLE_KICKER_RE.match(text)
    if not m:
        return "", text
    label = html.escape(m.group(1), quote=False)
    return f'<span class="role-kick">{label}</span> ', text[m.end():]


def _split_blocks(md: str) -> list[str]:
    """Split markdown into blank-line-delimited blocks, but keep a fenced code block (```` ``` ````…```` ``` ````)
    intact even when it contains blank lines. A naive blank-line split shatters a code block that has an
    internal blank line, so its later lines get parsed as prose (and e.g. `[x](y)` in the code turns into a
    stray link). This scanner tracks fence state so a fence's blank lines never break the block."""
    blocks: list[str] = []
    cur: list[str] = []
    in_fence = False
    for line in md.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            cur.append(line)
            in_fence = not in_fence
            continue
        if not in_fence and not stripped:
            if cur:
                blocks.append("\n".join(cur))
                cur = []
            continue
        cur.append(line)
    if cur:
        blocks.append("\n".join(cur))
    return blocks


def _inject_anchor_id(block_html: str, anchor_id: str) -> str:
    """Add `id="<anchor_id>"` to the first HTML tag of a rendered block, so a curated-index tag deep-links
    the concept's defining / exemplifying block. If the tag already carries an id (a heading with a
    `{#slug}` anchor), prepend an empty `<span id=…>` marker instead of clobbering the existing id."""
    m = re.match(r"\s*<([a-zA-Z0-9]+)((?:\s[^>]*)?)>", block_html)
    if m and " id=" not in m.group(2):
        idx = m.end(1)
        return block_html[:idx] + f' id="{html.escape(anchor_id, quote=True)}"' + block_html[idx:]
    # First tag already has an id (or no leading tag) — front the block with an anchor-only span.
    return f'<span id="{html.escape(anchor_id, quote=True)}"></span>' + block_html


# A THESIS blockquote leads with a bold `The <Name> Thesis.` label — authored as
# `> **The <Name> Thesis.** <statement>`, rendered into `<p><strong>The … Thesis.</strong> …`. Matched on
# the rendered inner HTML (a leading `<p>` whose first `<strong>` ends in the literal word `Thesis.`), so it
# is told apart from an ordinary `> **Term.**` definition callout (which stays a light sidenote).
_IS_THESIS_LEAD_RE = re.compile(r"^\s*<p>\s*<strong>\s*The\b.*?\b(?:Thesis|Principle)\.\s*</strong>", re.S)

# A DEFINITION blockquote leads with a bold `<Term>.` label (`> **Model.** …`) and is armed by an
# immediately-preceding `<!-- index-def: <slug> -->` for one of the four core terms — the vocabulary the
# theses ride on — plus `structured`, the adjective riding on the model definition. Rendered into the blue
# `def-box` (mirrors the thesis-box mechanism). The index-def context is the discriminator; this regex
# confirms the bold-lead shape.
_DEF_SLUGS = frozenset({"model", "agent", "engineering", "software-engineering", "structured"})
_IS_DEF_LEAD_RE = re.compile(r"^\s*<p>\s*<strong>", re.S)

# A DEFINITION sidenote is the light (non-core-term) cousin: a `> **Term.** …` aside whose bold lead ENDS
# in a period (`> **Churn.** …`, `> **Lint.** …`), authored into `<p><strong>Churn.</strong> …`. It carries
# a `def-inset` modifier so its definition body italicises while the bold Term stays upright. The trailing
# period inside the bold is the discriminator: it tells a `**Term.**` glossary/aside label apart from an
# em-led footnote (`> *A footnote…*`, no <strong> lead) and a plain sidenote (no bold lead) — BOTH of
# which, unarmed, now take the implicit `quote-implicit` fallback the blockquote-placement lint flags
# (author ratified the strict rule: em-lead is NOT an accepted rail declaration; only an explicit
# `<!-- sidenote -->` is). Theses and core-term def-boxes are classified earlier, so never reach it.
_IS_DEFN_SIDENOTE_LEAD_RE = re.compile(r"^\s*<p>\s*<strong>[^<]*\.\s*</strong>", re.S)


_BOOK_IR_MOD = None  # cached `book_ir` module handle (lazy — book_ir imports THIS module as its tokenizer SSOT)


def _book_ir():
    """Return the `book_ir` module, imported lazily to break the SSOT import cycle (book_ir imports this
    module for the shared tokenizer, so this module must NOT import book_ir at module load). The renderer's
    block-classification dispatch is single-sourced through it — one classifier feeds both render and analysis."""
    global _BOOK_IR_MOD
    if _BOOK_IR_MOD is None:
        import book_ir
        _BOOK_IR_MOD = book_ir
    return _BOOK_IR_MOD


def md_to_html(md: str, anchor_map: dict[tuple[str, str, int], str] | None = None,
               section_prefix: str | None = None, *,
               _index_occ: dict[tuple[str, str], int] | None = None) -> str:
    """Convert the markdown subset the chapters use into HTML.

    `anchor_map` (optional) maps `(concept-slug, "def"|"ex", occurrence-on-this-page)` → the anchor id the
    curated index links to. When a `<!-- index-def: … -->` / `<!-- index-example: … -->` tag is met, its
    anchor is attached to the FOLLOWING rendered block (per book/BUILD.md §6). Occurrences are counted
    per (slug, kind) in reading order to match `_harvest_concept_tags`.

    `section_prefix` (optional, e.g. "1.1") is the body chapter's `part.chapter` id. When set, each `## `
    (section) heading's visible text is stamped with a DISPLAY-ONLY `part.chapter.N` number (N = the
    section's 1-based order within the chapter). `None` (the default) leaves headings unnumbered — the
    blockquote recursion, floats pass, and word-count all call unprefixed, so only the per-chapter body
    build numbers. The number never alters a heading's `{#slug}` id anchor (see `_render_heading`)."""
    # Pull standard-markdown footnote DEFINITIONS (`[^label]: …` lines) out of the flow so they never render
    # as body paragraphs, and make this body's definitions available to `_render_footnote_marker` (called
    # from inline()). Footnote definitions are DOCUMENT-level (a `[^label]` in a blockquote or list resolves
    # against a chapter-level `[^label]:`), so we UNION into `_CITE_STATE["fn_defs"]` rather than replace —
    # a NESTED md_to_html (the blockquote recursion) whose inner body has no definitions then inherits the
    # enclosing chapter's, and an auxiliary full-body pass (float collection) still resolves every ref. The
    # authoritative per-chapter reset (fresh `fn_defs`/`fn_marks`/`fn_i`, so glyph numbering restarts) is done
    # by `_number_citations` before the chapter renders; NOT here, so recursion never renumbers mid-chapter.
    md, _fn_defs = collect_footnote_defs(md)
    if _fn_defs:
        _CITE_STATE["fn_defs"] = {**_CITE_STATE.get("fn_defs", {}), **_fn_defs}
    _ir = _book_ir()                        # the typed IR — the single classifier for the content dispatch
    out: list[str] = []
    blocks = _split_blocks(md)
    pending_anchors: list[str] = []         # anchor id(s) to attach to the next content block
    pending_table_caption: list[str] = []   # a `<!-- table: … -->` caption armed for the next table
    pending_label: list[str] = []           # a `<!-- label: … -->` cross-ref key armed for the next float
    pending_def: list[str] = []             # a core-term `index-def` armed for the next block (→ def-box)
    pending_pullquote: list[bool] = []      # a `<!-- pullquote -->` marker armed for the next blockquote
    pending_epigraph: list[bool] = []       # an `<!-- epigraph -->` marker armed for the next blockquote (inline chapter epigraph)
    pending_signature = False
    pending_inlinequote: list[bool] = []    # an `<!-- inline-quote -->` marker armed for the next blockquote (main-column quote)
    pending_sidenote: list[bool] = []       # a `<!-- sidenote -->` marker armed for the next blockquote (declared right-rail aside)
    pending_principlebox: list[bool] = []      # a `<!-- principlebox -->` marker armed for the next blockquote (part-opener box)
    pending_boxfamily: list[str] = []       # a `<!-- box-family: X -->` marker armed for the next blockquote (four-family grammar)
    pending_insetdomain: list[str] = []     # a `<!-- inset-domain: TAG -->` marker armed for the next inset (provenance badge)
    pending_boxweight: list[str] = []       # a `<!-- box-weight: W -->` marker armed for the next blockquote (reading-weight axis)
    pending_onepager: list[bool] = []       # a `<!-- case-onepager -->` marker armed for the next table (card)
    pending_convergence_key: list[bool] = []  # a `<!-- convergence-spread-key -->` marker → next table is the slim key
    spread_state: list[dict] = []           # open convergence spread(s): {start, split} indices into `out`
    # Nested insets share page occurrence order; pending anchors remain local.
    occ = {} if _index_occ is None else _index_occ

    def _with_label(frag: str) -> str:
        """Attach an armed `<!-- label: key -->` as `data-label` on the float's opening tag, so the
        numbering pre-pass can build the key→"Figure N" map the `[ref:key]` cross-reference resolves
        against. Consumes the pending label; a float with no armed label renders unchanged."""
        if pending_label:
            key = html.escape(pending_label.pop(0), quote=True)
            # Inject at the END of the opening tag (before `>`), NOT right after `<figure`: the float
            # regex and the numbering pass both key on `class="book-figure"` sitting immediately after
            # `<figure `, so a `data-label` wedged in front of `class` would make the float unmatchable.
            frag = re.sub(r"(<(?:figure|table)\b[^>]*?)>", rf'\1 data-label="{key}">', frag, count=1)
        return frag

    def _emit(block_html: str) -> None:
        # Attach every pending anchor. The first goes onto the block's own opening tag; extras (two tags
        # heading one block — a concept defined and another exemplified at the same paragraph) front the
        # block as empty anchor spans so each deep-link resolves.
        if pending_anchors:
            for extra in pending_anchors[1:]:
                block_html = f'<span id="{html.escape(extra, quote=True)}"></span>' + block_html
            block_html = _inject_anchor_id(block_html, pending_anchors[0])
            pending_anchors.clear()
        out.append(block_html)

    def _consume_index_tag(line: str) -> bool:
        """If `line` is a lone index-def / index-example tag, arm its anchor for the next block and return
        True. A tag may sit on its own line at the head of a block that ALSO holds the block it annotates
        (no blank line between), so this runs both on a standalone comment block and on a block's first
        line(s). Several tags may stack on one block."""
        s = line.strip()
        _md, _me = INDEX_DEF_RE.match(s), INDEX_EXAMPLE_RE.match(s)
        if not (_md or _me):
            return False
        slug = (_md or _me).group(1)
        kind = "def" if _md else "ex"
        if _md and slug in _DEF_SLUGS:
            pending_def.append(slug)   # arm the blue def-box for the term's defining blockquote
        n = occ.get((slug, kind), 0)
        occ[(slug, kind)] = n + 1
        if anchor_map is not None:
            got = anchor_map.get((slug, kind, n))
            if got is not None:
                pending_anchors.append(got)
        return True

    def _consume_leading_marker(line: str) -> bool:
        """Placement-robust marker strip. If `line` (the head of a block) is a whole marker comment the
        build consumes — an index tag, a `gloss:`/`gloss-only:`, or a bare `<!-- glossary-auto -->` — act on
        it and return True so the caller peels it off the block. This is what lets a marker sit glued to the
        prose it annotates (NO blank line between), matching META_RE's already-placement-robust behaviour:
        the author need not remember a blank line, and a glued marker leaks NOWHERE (the twice-shipped
        gloss-only-glued-to-prose bug). Each keyword acts as it would as a standalone block — `gloss:` emits
        its first-reference sidenote, `figure`/`figure-iframe`/`eq` render their display element, `gloss-only`
        / `glossary-auto` harvest/render — then is peeled. This covers the WHOLE argument-taking vocabulary
        uniformly (part-title/chapter-title are stripped earlier by META_RE, before block splitting)."""
        nonlocal pending_signature
        s = line.strip()
        if s == "<!-- letter-signature -->":
            pending_signature = True
            return True
        if _consume_index_tag(s):
            return True
        _gm = _GLOSS_RE.match(s)
        if _gm:
            # A gloss first-reference sidenote is itself a `**Term.**` definition inset, so it carries the
            # `def-inset` modifier (italic body, upright bold Term) like an authored `> **Term.**` blockquote.
            _emit(f'<blockquote class="aside-sidenote def-inset"><p><strong>{inline(_gm.group("term"))}.</strong> '
                  f'{inline(_gm.group("def"))}</p></blockquote>')
            return True
        if _GLOSS_ONLY_RE.match(s):
            return True  # glossary-only: harvested by _collect_glossary; renders nothing inline
        _wo = _WEB_ONLY_RE.match(s)
        if _wo:
            # Web-only line — render its inline markdown as a paragraph (the PDF projection drops the marker).
            _emit(f"<p>{inline(_wo.group('content'))}</p>")
            return True
        if s == "<!-- glossary-auto -->":
            items = "".join(f"<li><strong>{inline(t)}</strong> — {inline(d)}</li>"
                            for t, d in sorted(_GLOSSARY.items(), key=lambda kv: kv[0].lower()))
            _emit(f'<ul class="glossary">{items}</ul>')
            return True
        # Single-comment display directives (figure / figure-iframe / eq): render whichever it is, then peel.
        if s.startswith("<!--") and s.endswith("-->") and s.count("<!--") == 1:
            inner = s[4:].lstrip()
            if inner.startswith("figure-iframe:"):
                _emit(_figure_iframe_block(s))
                return True
            if inner.startswith("figure:"):
                _emit(_with_label(_figure_block(s)))
                return True
            if inner.startswith("stack-legend:"):
                # The build-generated linked constituent legend (Appendix A, §13.5): `<!-- stack-legend:
                # <stem> | <letter> | <idx> -->` → a <nav> of links to each part's on-page subsection.
                arg = s[len("<!--"):-len("-->")].strip()[len("stack-legend:"):].strip()
                stem, letter, idx = [p.strip() for p in arg.split("|")]
                _emit(_stack_legend_html(stem, letter, int(idx)))
                return True
            if inner.startswith("brick-grid:"):
                # The packed brick grid for one Appendix-C zone (§14): `<!-- brick-grid: <group> -->` → a CSS
                # grid of brick cells, spans computed by the packer.
                _emit(_brick_grid_html(s[len("<!--"):-len("-->")].strip()[len("brick-grid:"):].strip()))
                return True
            if inner.startswith("note-spread") or inner.startswith("note-fold"):
                # Keep-together wrappers (§13.6) are a PRINT/Typst guarantee — inert in HTML (the note prose
                # renders normally; HTML keep-together is best-effort CSS on the section wrapper). Consume so
                # the marker never leaks into the reader-visible page.
                return True
            if inner.startswith("table-landscape"):
                # A Typst-only per-table landscape directive (the flipped page is a PRINT/PDF layout choice) —
                # inert in HTML: the pipe table renders through the ordinary table path and web width relies on
                # CSS overflow. Consume so the marker never leaks into the reader-visible page (mirrors
                # note-spread; the Typst emitter wraps the next table in a flipped page).
                return True
            if s == "<!-- coda-rule -->":
                # `<!-- coda-rule -->` — EMITS the closing hairline (half the text measure, centered, more
                # air above than below) and consumes the marker. Unlike its `pullquote` neighbour it arms
                # nothing: the sentence beneath it renders as an ordinary paragraph, in body type. Full-string
                # match — the bare no-arg idiom shared with `glossary-auto` / `pullquote`.
                _emit('<hr class="coda-rule">')
                return True
            if s == "<!-- pullquote -->":
                # `<!-- pullquote -->` — arms the NEXT blockquote as a label-less pull-quote. Consumed
                # here so the marker never reaches reader-visible output (mirrors index-def arming
                # `pending_def` for def-box, in the same dispatch family). Full-string match (the bare
                # no-arg idiom used by `glossary-auto` above), since `inner` still carries the trailing `-->`.
                pending_pullquote.append(True)
                return True
            if s == "<!-- principlebox -->":
                # `<!-- principlebox -->` — arms the NEXT blockquote as a part-opener thesis box. Consumed
                # here so the marker never reaches reader-visible output (mirrors the `pullquote` arming
                # just above, same dispatch family). Full-string match — the bare no-arg idiom.
                pending_principlebox.append(True)
                return True
            if s == "<!-- epigraph -->":
                # `<!-- epigraph -->` — arms the NEXT blockquote as an INLINE chapter epigraph (main
                # column, `.chapter-epigraph`), overriding the plain-blockquote sidenote inference.
                # Consumed here like its `pullquote` sibling so the marker never leaks.
                pending_epigraph.append(True)
                return True
            if s == "<!-- inline-quote -->":
                # `<!-- inline-quote -->` — pins the NEXT blockquote to the MAIN reading column (an
                # ordinary inline quotation, never the right-rail sidenote). Consumed like `epigraph`.
                pending_inlinequote.append(True)
                return True
            if s == "<!-- sidenote -->":
                # `<!-- sidenote -->` — DECLARES the NEXT blockquote as a right-rail sidenote. The rail is
                # never reached by implicit inference (the blockquote-placement lint gates the plain
                # fallback); this marker is how an author asks for it. Consumed like its siblings.
                pending_sidenote.append(True)
                return True
            if inner.startswith("box-family:"):
                # `<!-- box-family: X -->` — arms the semantic visual treatment for the NEXT blockquote.
                # Consumed here so the marker never reaches reader-visible output (mirrors the arming family
                # above). The family value outranks the content-based klass inference in `_render_blockquote`.
                pending_boxfamily.append(inner[len("box-family:"):-len("-->")].strip())
                return True
            if inner.startswith("inset-domain:"):
                # `<!-- inset-domain: TAG -->` — the inset provenance badge (upper-right). Armed for the NEXT
                # blockquote; rendered only when the box is an inset. Consumed + stripped like its siblings.
                pending_insetdomain.append(inner[len("inset-domain:"):-len("-->")].strip())
                return True
            if inner.startswith("inset-size:"):
                # `<!-- inset-size: small -->` — a Typst-only directive (small-font, one-page inset). Consumed +
                # stripped here so it never leaks into HTML; the print emitter (book_typst.py) applies it.
                return True
            if inner.startswith(("print-columns-start:", "print-columns-end:")):
                return True  # native print layout boundary; no web-visible content
            if inner.startswith("box-weight:"):
                # `<!-- box-weight: aside|callout|deep-dive -->` — arms the reading-weight treatment for the
                # NEXT blockquote (orthogonal to box-family/inset-domain). Consumed + stripped like its siblings.
                pending_boxweight.append(inner[len("box-weight:"):-len("-->")].strip())
                return True
            if inner.startswith("case-onepager"):
                # `<!-- case-onepager -->` — arms the NEXT table as a per-case one-pager CARD (a light
                # left-ruled wrapper, per-case-onepager-DESIGN §5). Consumed here so the marker never leaks;
                # the table renders normally and is wrapped in `<div class="case-onepager">` below.
                pending_onepager.append(True)
                return True
            if inner.startswith("convergence-spread-end"):
                # Close the spread: everything emitted since `convergence-spread` is the LEFT panel (matrix +
                # legend) up to the split, the RIGHT panel (the key) after it. Splice them into one
                # `.convergence-spread` two-column block. The two <table>s survive intact, so the float pass
                # still numbers them and `[ref:]` still resolves.
                if spread_state:
                    st = spread_state.pop()
                    split = st["split"] if st["split"] is not None else len(out)
                    left = "".join(out[st["start"]:split])
                    right = "".join(out[split:])
                    del out[st["start"]:]
                    out.append(f'<div class="convergence-spread"><div class="cs-panel cs-matrix">{left}'
                               f'</div><div class="cs-panel cs-key">{right}</div></div>')
                return True
            if inner.startswith("convergence-spread-key"):
                # The divider: the left panel ends here, the key panel begins, and the next table renders as the
                # slim key (construct folded to a small-caps subtitle).
                if spread_state:
                    spread_state[-1]["split"] = len(out)
                pending_convergence_key.append(True)
                return True
            if inner.startswith("convergence-spread"):
                # Open a spread — record where the left panel begins in the emit stream.
                spread_state.append({"start": len(out), "split": None})
                return True
            if inner.startswith("label:"):
                # A cross-ref key for the NEXT float: `<!-- label: <key> -->`. Armed here, consumed by
                # `_with_label` when the figure/mermaid/table emits, which stamps it as `data-label`.
                pending_label.append(s[len("<!--"):-len("-->")].strip()[len("label:"):].strip())
                return True
            if inner.startswith("table:"):
                # A caption for the NEXT table: `<!-- table: <full caption> [short: <short>] -->`. Armed
                # here, consumed when the pipe table renders (which wraps it in a <caption>). All tables are
                # numbered "Table N" regardless; a directive is only needed to give one a caption + a list
                # of floats entry.
                pending_table_caption.append(
                    s[len("<!--"):-len("-->")].strip()[len("table:"):].strip())
                return True
            if inner.startswith("eq:"):
                latex = s[len("<!--"):-len("-->")].strip()[len("eq:"):].strip()
                if bookmath.is_boxed(latex):
                    _emit(f'<div class="book-eq-boxed-wrap"><span class="book-eq-boxed">{bookmath.to_mathml(bookmath.strip_boxed(latex), display=True)}</span></div>')
                else:
                    _emit(f'<div class="book-eq">{bookmath.to_mathml(latex, display=True)}</div>')
                return True
            if inner.startswith("point:"):
                # `<!-- point: <slug> | <claim> [| terms: …] -->` — the induced canonical point of the
                # paragraph it heads (the drain notation). An INERT decorator: consumed and stripped, renders
                # NOTHING (the outline model reads it from the IR, not the HTML). Peeled here so it never
                # reaches the lone-comment passthrough and leaks; degradation-friendly and byte-identical.
                return True
            if inner.startswith("section-terms:"):
                # `<!-- section-terms: <t1>, <t2> -->` — the tier-1 sibling of `point`: names the major
                # concepts a section develops (the drain notation). Equally INERT — consumed, stripped,
                # renders NOTHING (the reverse index reads it from the IR). Same byte-identical guarantee.
                return True
            if inner.startswith("part-foreshadows:"):
                # `<!-- part-foreshadows: <spine-id>, … -->` — a Part opener's declaration of the spine
                # claims it foreshadows (the traceability notation). INERT like `point`/`section-terms`:
                # consumed, stripped, renders NOTHING (the opener-traceability lint reads it from source).
                return True
            if inner.startswith("slogan:"):
                # `<!-- slogan: <id> -->` — an author tag marking a registered slogan occurrence (canonical
                # landing or blunt referential). INERT like `point`/`section-terms`/`part-foreshadows`:
                # consumed, stripped, renders NOTHING (the slogan-density lint harvests it from source).
                return True
        return False

    skip_blocks: set[int] = set()   # blocks already consumed as a figure caption (folded into the <figure>)
    section_no = 0                   # per-chapter `## ` section counter (only used when section_prefix is set)
    for _bi, block in enumerate(blocks):
        if _bi in skip_blocks:
            continue
        block = block.strip("\n")
        if not block.strip():
            continue
        # ── Worked-Examples gallery (`<!-- worked-examples: KEY -->` … `<!-- worked-examples-end -->`).
        # Collect the bracketed span (this block's remainder + following blocks, added to `skip_blocks`) up to
        # the end marker, hand the raw inner markdown to the shared parser, and emit ONE `.worked-examples`
        # section. Intercepted HERE — before the marker-peel + mid-block-marker guard below — so the inner
        # `<!-- takeaway -->` divider is never mistaken for a leaked/mis-placed marker (the whole gallery is
        # one authored unit). Mirrors the Typst emitter's `worked-examples` directive collector.
        _wex_lines = block.splitlines()
        _wex_open = _ir.WEX_OPEN_RE.match(_wex_lines[0].strip())
        if _wex_open:
            inner_chunks: list[str] = []
            ended = False

            def _take_until_end(src_lines: list[str]) -> None:
                nonlocal ended
                kept: list[str] = []
                for ln in src_lines:
                    if _ir.WEX_END_RE.match(ln.strip()):
                        ended = True
                        break
                    kept.append(ln)
                if kept:
                    inner_chunks.append("\n".join(kept))

            _take_until_end(_wex_lines[1:])
            j = _bi + 1
            while not ended and j < len(blocks):
                skip_blocks.add(j)
                _take_until_end(blocks[j].strip("\n").splitlines())
                j += 1
            we = _ir.parse_worked_examples(_wex_open.group("key"), "\n\n".join(inner_chunks))
            _emit(_render_worked_examples_html(we))
            continue
        # Peel every leading marker comment off the block (placement-robust — a marker may sit glued to the
        # prose it heads, NO blank line between). `_consume_leading_marker` acts on each (index tag → arm
        # anchor; gloss → emit sidenote; gloss-only / glossary-auto → harvest/render) and returns True so it
        # is stripped from the block. A block may be JUST markers (blank line follows) or markers PLUS the
        # prose they head (no blank line) — this handles both, so a glued marker leaks NOWHERE.
        blk_lines = block.splitlines()
        while blk_lines and _consume_leading_marker(blk_lines[0]):
            blk_lines = blk_lines[1:]
        if not blk_lines:
            continue  # the block was nothing but marker comment(s)
        # A marker heads the block it annotates — a MID-block marker (prose above it in the same block) would
        # silently leak into the rendered <p>. Fail loud so the author moves it to the block boundary rather
        # than shipping a raw comment. (The head case above already consumed leading markers.)
        for _ln in blk_lines[1:]:
            if _MARKER_COMMENT_RE.match(_ln.strip()):
                raise SystemExit(
                    f"notation marker must head its block (blank line before it, or move above the prose): "
                    f"mid-block marker {_ln.strip()!r}")
        block = "\n".join(blk_lines)
        # A core-term index-def arms the blue def-box for the block it heads (this content block). Capture
        # and clear here so it applies to exactly the next content block, never leaking further.
        def_armed = bool(pending_def)
        pending_def.clear()
        pullquote_armed = bool(pending_pullquote)
        pending_pullquote.clear()
        epigraph_armed = bool(pending_epigraph)
        pending_epigraph.clear()
        inlinequote_armed = bool(pending_inlinequote)
        pending_inlinequote.clear()
        sidenote_armed = bool(pending_sidenote)
        pending_sidenote.clear()
        principlebox_armed = bool(pending_principlebox)
        pending_principlebox.clear()
        boxfamily_armed = pending_boxfamily[0] if pending_boxfamily else None
        pending_boxfamily.clear()
        insetdomain_armed = pending_insetdomain[0] if pending_insetdomain else None
        pending_insetdomain.clear()
        boxweight_armed = pending_boxweight[0] if pending_boxweight else None
        pending_boxweight.clear()
        stripped = block.strip()
        # ── The A-flip: one classifier, one renderer per node kind. ────────────────────────────────
        # Classification is single-sourced through the typed IR (`book_ir.classify_render_block`, which
        # wraps the IR's `_classify_prose`), and each kind renders through the extracted `_render_*`
        # primitive. The marker-arming state above (pending label / caption / anchors, gloss sidenotes)
        # stays in this loop — it is the placement-robust arming layer the content dispatch consumes.
        # This replaces the old inline prefix-testing cascade; the emit is byte-identical.
        kind = _ir.classify_render_block(block)

        if kind is _ir.BlockKind.CODE_INSET:
            _emit(_render_inset(block))
            continue
        if kind is _ir.BlockKind.MERMAID:
            # A standalone diagram is a numbered figure; fold an immediately-following one-line italic
            # paragraph (`*…*`) in as its <figcaption>, and skip that block. `_with_label` stamps any
            # armed `<!-- label: -->` so the numbering pass can key the `[ref:]` cross-reference.
            caption_md = None
            if _bi + 1 < len(blocks):
                _nb = blocks[_bi + 1].strip()
                if (_nb.startswith("*") and not _nb.startswith("**")
                        and _nb.endswith("*") and "```" not in _nb and "\n\n" not in _nb):
                    caption_md = _nb.strip("*").strip()
                    skip_blocks.add(_bi + 1)
            _emit(_with_label(_render_mermaid_figure(block, caption_md)))
            continue
        if kind is _ir.BlockKind.CODE:
            _emit(_render_code(block))
            continue
        # A blockquote renders its inner content recursively (its own `md_to_html` pass over the
        # prefix-stripped body handles any inner directive AND strips any inner stray comment), so it MUST
        # be dispatched with the block INTACT — before the prose-block stray-comment strip below. Left to
        # that strip, a legitimate directive living inside the quote (an inline `> <!-- figure: … -->` inset
        # diagram) is deleted as if it were a stray authoring comment, silently dropping the figure.
        if kind is _ir.BlockKind.BLOCKQUOTE:
            _emit(_render_blockquote(block, is_def=def_armed, is_pullquote=pullquote_armed,
                                     is_principlebox=principlebox_armed,
                                     is_epigraph=epigraph_armed, is_inline_quote=inlinequote_armed,
                                     is_sidenote=sidenote_armed,
                                     box_family=boxfamily_armed, inset_domain=insetdomain_armed,
                                     box_weight=boxweight_armed, anchor_map=anchor_map,
                                     _index_occ=occ))
            continue
        # Gap-marker callouts (`[FILL IN: …]` / `[MORE CHAPTERS FOLLOW: …]`) — the IR classifies these as
        # PARA (they are prose-shaped), so the renderer keeps the shape test for them just ahead of prose.
        if stripped.startswith("[FILL IN:") or stripped.startswith("[MORE CHAPTERS FOLLOW:"):
            _emit(_render_gap_marker(block))
            continue
        # Strip any HTML comment still in this (prose-like) block. Every recognized display/arming directive
        # was already consumed + peeled by `_consume_leading_marker` in the block-head pass; a comment that
        # survives to here is a STRAY authoring TODO/note (its leading token is not in the notation
        # vocabulary — the `stray-book-comment` lint guards the source). Left in, it leaks: raw here (an
        # invisible HTML comment) and as VISIBLE text in the Typst/PDF projection. Drop it. Code / mermaid /
        # inset blocks (which may hold a literal `<!-- … -->`) were emitted and `continue`d above, so this
        # only ever touches prose. A block that was nothing but a stray comment strips to empty and is skipped.
        if "<!--" in block:
            block = _STRAY_COMMENT_RE.sub("", block).strip("\n")
            stripped = block.strip()
            if not stripped:
                continue
        if kind is _ir.BlockKind.HEADING:
            # Section-level (`## `) headings in a body chapter carry a `part.chapter.N` display prefix.
            # N counts `## ` headings in reading order; `###`/`####` subsections stay unnumbered (3-level
            # scheme). Deeper levels don't advance the counter, so the section number is stable.
            heading_no = None
            if section_prefix is not None and block.strip().startswith("## ") and not _heading_unnumbered(block):
                section_no += 1
                heading_no = f"{section_prefix}.{section_no}"
            _emit(_render_heading(block, heading_no))
            continue
        if kind is _ir.BlockKind.TABLE:
            if pending_convergence_key:
                pending_convergence_key.clear()
                tbl = _render_convergence_key_table(block)
            else:
                tbl = _render_pipe_table(block)
            if pending_table_caption:
                cap_el = _caption_el("caption", pending_table_caption.pop(0))
                tbl = re.sub(r"(<table\b[^>]*>)", lambda mm: mm.group(1) + cap_el, tbl, count=1)
            tbl = _with_label(tbl)
            if pending_onepager:
                # A `<!-- case-onepager -->` marker heads this table: wrap it as a light card. The inner
                # <table> survives, so the float-numbering pass still finds it and `[ref:]` still resolves.
                pending_onepager.clear()
                tbl = f'<div class="case-onepager">{tbl}</div>'
            _emit(tbl)
            continue
        if kind is _ir.BlockKind.LIST:
            _emit(_render_unordered_list(block))
            continue
        if kind is _ir.BlockKind.ORDERED_LIST:
            # Pandoc separates developed list items with blank lines. They are
            # still one list; rendering each block independently restarts at 1.
            items = [block]
            for following in range(_bi + 1, len(blocks)):
                candidate = blocks[following].strip("\n")
                if _ir.classify_render_block(candidate) is not _ir.BlockKind.ORDERED_LIST:
                    break
                items.append(candidate)
                skip_blocks.add(following)
            _emit(_render_ordered_list("\n".join(items)))
            continue
        # Paragraph (the IR's PARA fall-through).
        paragraph = _render_paragraph(block)
        if pending_signature:
            paragraph = paragraph.replace("<p>", '<p class="letter-signature">', 1)
            pending_signature = False
        _emit(paragraph)
    return "\n".join(out)


def _strip_blockquote_prefix(line: str) -> str:
    """Drop a leading `> ` (or bare `>`) from one blockquote line, so the inner content can be
    re-rendered as markdown. A `>` with nothing after it becomes a blank line (a paragraph break
    inside the quote)."""
    s = line.strip()
    if s.startswith("> "):
        return s[2:]
    if s == ">":
        return ""
    return s.lstrip(">")


_TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def _is_pipe_table(block: str) -> bool:
    """A block is a pipe table when it has at least two lines, every line contains a `|`, and the
    second line is a `|---|---|` separator row."""
    lines = block.splitlines()
    if len(lines) < 2 or "|" not in lines[0]:
        return False
    return bool(_TABLE_SEP_RE.match(lines[1]))


def _split_table_row(row: str) -> list[str]:
    """Split one `| a | b | c |` row into its cells, dropping the outer empties from the leading and
    trailing pipe."""
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    return cells


def _col_alignments(sep_row: str) -> list[str]:
    """Read GFM per-column alignment off the separator row (line 2): a trailing colon (`---:`) marks a
    right-aligned column, which the booktabs style renders with the `.num` class (numbers right-align so a
    reader compares magnitudes down the column). A leading+trailing colon (`:-:`) is center; a bare `---`
    or leading-colon is the left default. Returns a class string ("" left, " class=\"num\"" right) per column."""
    out: list[str] = []
    for spec in _split_table_row(sep_row):
        s = spec.strip()
        right = s.endswith(":") and not s.startswith(":")  # `---:` only → numeric right-align
        out.append(' class="num"' if right else "")
    return out


def _render_pipe_table(block: str) -> str:
    """Render a GitHub-flavored pipe table into an HTML <table> with a <thead> and <tbody>. The
    separator row (line 2) is consumed for structure (and per-column alignment), not rendered. A column
    whose separator ends in a colon (`---:`) right-aligns via `.num` for the booktabs style (drawing/tables.md)."""
    lines = block.splitlines()
    header = _split_table_row(lines[0])
    aligns = _col_alignments(lines[1]) if len(lines) > 1 else []

    def _cls(i: int) -> str:
        return aligns[i] if i < len(aligns) else ""

    body_rows = [_split_table_row(ln) for ln in lines[2:] if ln.strip()]
    trs = []
    for row in body_rows:
        tds = "".join(f"<td{_cls(i)}>{inline(c)}</td>" for i, c in enumerate(row))
        trs.append(f"<tr>{tds}</tr>")
    # A pipe table whose header row is entirely empty is the catalogue's "metadata card" idiom (`| | |`) — a
    # key/value reference box, not a numbered content table. Render it as an unnumbered `.meta-card` (no
    # <thead>, and excluded from the `Table N` float-numbering pass by `_FLOAT_RE`). Real tables keep their
    # header + number.
    if all(not c.strip() for c in header):
        return f'<table class="book-table meta-card"><tbody>{"".join(trs)}</tbody></table>'
    thead = "".join(f"<th{_cls(i)}>{inline(c)}</th>" for i, c in enumerate(header))
    return (
        '<table class="book-table"><thead><tr>'
        f"{thead}</tr></thead><tbody>{''.join(trs)}</tbody></table>"
    )


def _render_convergence_key_table(block: str) -> str:
    """The convergence KEY as a slim 3-column reference (the right panel of a convergence spread). Reads the
    4-column key markdown (`# | Pattern | Construct | statement`) and DROPS the Construct column, folding the
    construct into a small-caps subtitle beneath the pattern name (Layer-3 index info, not a comparison axis —
    tables.md author review). Stays a `<table class="book-table">` so the float pass numbers it and
    `[ref:convergence-*-key]` resolves; only the Pattern cell is reshaped (name over a `.pat-construct` line)."""
    lines = block.splitlines()
    body_rows = [_split_table_row(ln) for ln in lines[2:] if ln.strip()]
    trs = []
    for row in body_rows:
        row = (row + [""] * 4)[:4]
        key, name, construct, statement = row
        construct_disp = construct.replace("-", " ")
        patt = (f'<span class="pat-name">{inline(name)}</span>'
                f'<span class="pat-construct">{inline(construct_disp)}</span>')
        trs.append(f"<tr><td>{inline(key)}</td><td>{patt}</td><td>{inline(statement)}</td></tr>")
    thead = "<th>#</th><th>Pattern</th><th>What the source establishes</th>"
    return ('<table class="book-table convergence-key"><thead><tr>'
            f"{thead}</tr></thead><tbody>{''.join(trs)}</tbody></table>")


def _render_worked_examples_html(we) -> str:
    """Render a parsed Worked-Examples gallery (`book_ir.WorkedExamples`) into one `.worked-examples` section:
    a fixed "Worked Examples" title, one `.wex-case` per source (a bold source lead-in + the authored gloss),
    and the accent-ruled `.wex-takeaway` that names the shared abstraction. The gloss + Takeaway are authored
    prose passed through `inline` (their sentences are collapsed to one paragraph); only the source labels and
    the block shape are structural. The `data-construct` attribute records the matrix weld for the join lint."""
    cases_html: list[str] = []
    for c in we.cases:
        src = html.escape(c.source)
        prose = inline(" ".join(c.prose_md.split()))
        cases_html.append(
            f'<div class="wex-case"><p><span class="wex-src">{src}.</span> {prose}</p></div>')
    takeaway = ""
    if we.takeaway_md:
        takeaway = ('<div class="wex-takeaway"><p><span class="wex-tk-label">Takeaway.</span> '
                    f'{inline(" ".join(we.takeaway_md.split()))}</p></div>')
    key = html.escape(we.construct_key, quote=True)
    return (f'<section class="worked-examples" data-construct="{key}">'
            '<h4 class="wex-title">Worked Examples</h4>'
            f'{"".join(cases_html)}{takeaway}</section>')


# ── Per-block-kind content renderers ──────────────────────────────────────────────────────────────
# Extracted verbatim from `md_to_html`'s block loop so a single dispatch table maps each IR `BlockKind`
# to its HTML. These are the "render each node kind to HTML" primitives of the C→A migration: the emit
# loop below walks the block segmentation and calls the one that matches, rather than re-testing string
# prefixes inline. Each returns the SAME HTML the old inline branch produced (byte-identical build).

def _render_inset(block: str) -> str:
    """A titled INSET — `<!-- inset: <title> -->` glued to the head of a fenced code block — lifted into a
    set-apart box (a `<figure class="code-inset">` with a demoted `inset-title` label, NOT an <hN>, so no
    heading-order break). A mermaid fence renders to a static inline SVG; any other fence to <pre><code>."""
    lines = block.strip().splitlines()
    title = _INSET_RE.match(lines[0].strip()).group("title")
    lines = lines[1:]  # drop the inset marker; the rest is the fence
    lang = lines[0].strip()[3:].strip().lower()
    inner_lines = lines[1:]
    if inner_lines and inner_lines[-1].strip() == "```":
        inner_lines = inner_lines[:-1]
    inner = "\n".join(inner_lines)
    body = (render_mermaid_svg(inner) if lang == "mermaid"
            else f"<pre><code>{html.escape(inner, quote=False)}</code></pre>")
    return f'<figure class="code-inset"><p class="inset-title">{inline(title)}</p>{body}</figure>'


def _render_code(block: str) -> str:
    """A non-mermaid fenced block → a plain <pre><code>."""
    lines = block.splitlines()
    inner_lines = lines[1:]
    if inner_lines and inner_lines[-1].strip() == "```":
        inner_lines = inner_lines[:-1]
    inner = "\n".join(inner_lines)
    return f"<pre><code>{html.escape(inner, quote=False)}</code></pre>"


def _render_mermaid_figure(block: str, caption_md: str | None) -> str:
    """A standalone ```mermaid fence → a numbered `<figure class="book-figure diagram-figure">` holding the
    static inline SVG, with an optional folded italic-paragraph <figcaption>. `caption_md` is the folded
    following-paragraph caption text (already stripped of its `*…*`), or None."""
    lines = block.splitlines()
    inner_lines = lines[1:]
    if inner_lines and inner_lines[-1].strip() == "```":
        inner_lines = inner_lines[:-1]
    inner = "\n".join(inner_lines)
    svg = render_mermaid_svg(inner)
    cap_html = _caption_el("figcaption", caption_md) if caption_md is not None else ""
    return f'<figure class="book-figure diagram-figure">{svg}{cap_html}</figure>'


def _render_gap_marker(block: str) -> str:
    """A `[FILL IN: …]` / `[MORE CHAPTERS FOLLOW: …]` gap-marker callout → a plain <div> (not <aside>: two
    markers on one page would trip the unique-landmark accessibility rule)."""
    stripped = block.strip()
    kind = "fill" if stripped.startswith("[FILL IN:") else "more"
    label = "FILL IN" if kind == "fill" else "MORE CHAPTERS FOLLOW"
    inner = stripped[stripped.index(":") + 1:].rstrip("]").strip()
    return (f'<div class="marker marker-{kind}">'
            f'<span class="marker-tag">{label}</span> {inline(inner)}</div>')


def _render_heading(block: str, section_no: str | None = None) -> str:
    """A `#`..`######` heading → the matching <hN>. A trailing `{#slug}` sets the id anchor (stripped from the
    visible text); an `## ` may carry a leading `[role: Name]` kicker.

    `section_no` (e.g. "1.1.3") is a DISPLAY-ONLY `part.chapter.section` prefix stamped on a `## ` (section)
    heading's visible text for in-chapter reference. It is prose, not structure: it never touches the `{#slug}`
    id anchor (the anchor is peeled off first by `_heading_anchor`), so every cross-ref, index-def, and
    glossary pointer keeps resolving. Passed only for body chapters (Parts 1-5) by the per-chapter build;
    `None` (the default) — front/back-matter, appendix, blockquotes, floats, word-count — renders unnumbered."""
    stripped = block.strip()
    deep = re.match(r"^(#{3,6}) (.*)$", stripped, re.DOTALL)
    if deep:
        level = len(deep.group(1))
        txt, anc = _heading_anchor(deep.group(2))
        return f"<h{level}{anc}>{inline(txt)}</h{level}>"
    if stripped.startswith("## "):
        txt, anc = _heading_anchor(stripped[3:])
        kick, txt = _role_kicker(txt)
        num = f'<span class="sec-num">{html.escape(section_no)}</span> ' if section_no else ""
        return f"<h2{anc}>{num}{kick}{inline(txt)}</h2>"
    txt, anc = _heading_anchor(stripped[2:])
    return f"<h1{anc}>{inline(txt)}</h1>"


# The closed reading-weight vocabulary (`<!-- box-weight: … -->`): the ONE list both projections validate
# against (book_typst.py imports it), so an unknown weight fails the build loudly instead of silently
# rendering as an unweighted box.
BOX_WEIGHTS = ("aside", "callout", "deep-dive")


def _render_blockquote(block: str, is_def: bool = False, is_pullquote: bool = False,
                       is_principlebox: bool = False, is_epigraph: bool = False,
                       is_inline_quote: bool = False, is_sidenote: bool = False,
                       box_family: "str | None" = None,
                       inset_domain: "str | None" = None, box_weight: "str | None" = None,
                       anchor_map: dict[tuple[str, str, int], str] | None = None,
                       _index_occ: dict[tuple[str, str], int] | None = None) -> str:
    """A blockquote (every line starts with `>`) → a classified `<blockquote>`. Its inner content is itself
    markdown (heading + prose + a `> ```mermaid ``` fence), rendered recursively; an inner heading is demoted
    to a styled `inset-title` paragraph (no document-outline break). An explicit `<!-- box-family: X -->`
    marker (`box_family` ∈ {canonical, inset, model-card, evidence, move}) OUTRANKS all shape inference: it forces
    the `box-<family>` class of the semantic visual grammar (box-grammar-IMPL-260823), with an
    `inset-domain` provenance badge on insets (a `CAVEAT` badge for the §6.5 conjecture box) and a MODEL CARD
    corner on model cards. Absent a family marker, the class is picked by shape: an explicit `<!-- epigraph -->`
    (`is_epigraph` → the inline `chapter-epigraph`) or `<!-- inline-quote -->` (`is_inline_quote` → the
    main-column `quote-inline`) marker is checked first — each pins the quote to the reading column so the
    plain-blockquote sidenote inference below can never rail-float it; an explicit `<!-- sidenote -->`
    (`is_sidenote` → `aside-sidenote sidenote-declared`) declares the rail; then an explicit `<!-- pullquote -->`
    marker (`is_pullquote`) → the label-less `pull-quote` (an author declaration outranks
    lead-text inference); an explicit `<!-- principlebox -->` marker (`is_principlebox`) → the green
    `thesis-box` panel, checked BEFORE the concept-inset title test so a TITLED part-opener box (whose
    `### TITLE` demotes to an `inset-title`) is not mis-read as a concept-inset; a demoted label →
    `concept-inset`; a `**The … Thesis.**` lead → `thesis-box`; a `**Term.**` lead armed by a core-term
    `index-def` (`is_def`) → the blue `def-box`; a non-core `**Term.**` bold-period lead → the light
    `aside-sidenote def-inset`; else the IMPLICIT fallback `aside-sidenote quote-implicit` — including an
    UNARMED em-led aside (`> *A footnote on …*`; the em-lead convention is not an accepted declaration) —
    which the blockquote-placement lint flags as an error: nothing lands in the rail undeclared."""
    inner_md = "\n".join(_strip_blockquote_prefix(ln) for ln in block.splitlines())
    inner_html = md_to_html(inner_md, anchor_map=anchor_map, _index_occ=_index_occ)
    inner_html = re.sub(r"<h[1-6]([^>]*)>(.*?)</h[1-6]>", r'<p class="inset-title"\1>\2</p>', inner_html, flags=re.S)
    # A formal principle or cycle closes Key Ideas in centered italics.
    # Authoring uses ordinary emphasis; restrict this treatment to opener boxes.
    if is_principlebox:
        inner_html = re.sub(r'<p><em>((?:(?!</em>).)+)</em></p>\s*$',
                            r'<p class="opener-statement" style="text-align: center"><em>\1</em></p>',
                            inner_html, flags=re.S)
    # A concept-inset heading is authored as `### Inset I<N> — <Title>` so the source carries a stable
    # number for editing; the DISPLAYED label shows the TITLE ONLY. Strip the `Inset I<N> —` prefix from
    # the rendered label (the id/anchor on the <p> is untouched, so intra-book links still resolve). This
    # also moots any "insets out of numeric order" reading — the reader never sees a number.
    inner_html = re.sub(r'(<p class="inset-title"[^>]*>)\s*Inset\s+I\d+\s*—\s*', r'\1', inner_html)
    # READING-WEIGHT axis (`box-weight` marker) — a CLASS the weight CSS keys off, composed onto whatever
    # family/inferred class the box already carries (two independent axes: kind × weight). deep-dive adds
    # the structural DEEP DIVE label and drops a redundant "Deep dive — " title prefix (renderer-level
    # display transform, like the "Inset I<N> —" strip above — the source title is untouched).
    if box_weight and box_weight not in BOX_WEIGHTS:
        raise SystemExit(f"unknown box-weight {box_weight!r} — expected one of {BOX_WEIGHTS}")
    weight_cls = f" bw-{box_weight}" if box_weight else ""
    weight_label = ""
    if box_weight == "deep-dive":
        inner_html = re.sub(r'(<p class="inset-title"[^>]*>)\s*Deep dive\s*—\s*', r'\1', inner_html)
        weight_label = '<span class="bw-label">DEEP DIVE</span>'
    if box_family:
        # The explicit four-family grammar (box-grammar-IMPL-260823) — outranks the shape inference below.
        furniture = ""
        if box_family == "definition":
            inner_html = re.sub(r'(<p class="inset-title"[^>]*>)\s*Definition\s*—\s*', r'\1', inner_html)
            inner_html = re.sub(r'(<p class="inset-title"[^>]*>)',
                                r'\1<span class="definition-label">DEFINITION</span> ',
                                inner_html, count=1)
        elif box_family == "inset" and inset_domain:
            _cav = " box-badge-caveat" if inset_domain == "CAVEAT" else ""
            furniture = f'<span class="box-badge{_cav}">{html.escape(inset_domain)}</span>'
        elif box_family == "model-card":
            furniture = '<span class="box-corner">MODEL CARD</span>'
        return f'<blockquote class="box-{box_family}{weight_cls}">{furniture}{weight_label}{inner_html}</blockquote>'
    if is_epigraph:
        # An author-declared INLINE chapter epigraph (`<!-- epigraph -->`) — main column, italic
        # quotation with the attribution paragraph beneath; never the sidenote rail.
        klass = "chapter-epigraph"
    elif is_inline_quote:
        # An author-declared main-column quote (`<!-- inline-quote -->`) — the base blockquote look,
        # pinned to the reading column; the class names the routing (no dedicated CSS).
        klass = "quote-inline"
    elif is_sidenote:
        # An author-DECLARED right-rail sidenote (`<!-- sidenote -->`) — the same `aside-sidenote`
        # rendering the rail always used, but reached by declaration, not inference. The extra
        # `sidenote-declared` class names the routing (no dedicated CSS keys off it).
        klass = "aside-sidenote sidenote-declared"
    elif is_pullquote:
        klass = "pull-quote"
    elif is_principlebox:
        klass = "thesis-box"
    elif 'class="inset-title"' in inner_html:
        klass = "concept-inset"
    elif _IS_THESIS_LEAD_RE.search(inner_html):
        klass = "thesis-box"
    elif is_def and _IS_DEF_LEAD_RE.search(inner_html):
        klass = "def-box"
    elif _IS_DEFN_SIDENOTE_LEAD_RE.search(inner_html):
        klass = "aside-sidenote def-inset"
    else:
        # The IMPLICIT fallback: no marker, no recognized lead. This includes an UNARMED em-led aside
        # (`> *A footnote on …*`) — the author ratified the STRICT rule: the em-lead convention is not
        # an accepted rail declaration, so nothing lands in the right rail by inference of any kind.
        # The `quote-implicit` class marks this path in the built HTML so the blockquote-placement lint
        # (book/lint_blockquote_placement.py, which reads THIS renderer's output) can flag it; the author
        # must arm the quote (`inline-quote`/`epigraph` for the reading column, `sidenote` for the rail).
        # CSS keys only on `.aside-sidenote`, so a residual site renders exactly as before while the
        # lint is red on it.
        klass = "aside-sidenote quote-implicit"
    return f'<blockquote class="{klass}{weight_cls}">{weight_label}{inner_html}</blockquote>'


def _render_unordered_list(block: str) -> str:
    """An unordered list — items open with `- `; a following non-`- ` line is a wrapped continuation folded
    into the current item so a wrapped bullet stays one <li>."""
    li_texts: list[str] = []
    for ln in block.splitlines():
        s = ln.strip()
        if s.startswith("- "):
            li_texts.append(s[2:])
        elif li_texts:
            li_texts[-1] += " " + s
        else:
            li_texts.append(s)
    items = "".join(f"<li>{inline(t)}</li>" for t in li_texts)
    return f"<ul>{items}</ul>"


def _render_ordered_list(block: str) -> str:
    """An ordered list — items open with `N. `; wrapped continuations fold into the current item (same as
    the unordered case)."""
    oli: list[str] = []
    first = re.match(r"^\s*(\d+)\.\s", block)
    start = int(first.group(1)) if first else 1
    for ln in block.splitlines():
        s = ln.strip()
        if re.match(r"^\d+\.\s", s):
            oli.append(re.sub(r"^\d+\.\s+", "", s))
        elif oli:
            oli[-1] += " " + s
        else:
            oli.append(s)
    items = "".join(f"<li>{inline(t)}</li>" for t in oli)
    start_attr = f' start="{start}"' if start != 1 else ""
    return f"<ol{start_attr}>{items}</ol>"


def _render_paragraph(block: str) -> str:
    """Join soft wraps; keep explicit Markdown line breaks (e.g., a signature)."""
    runs = re.split(r"(?<!\\)\\\n", block)
    return "<p>" + "<br>".join(inline(" ".join(ln.strip() for ln in run.splitlines())) for run in runs) + "</p>"


# ── Web stylesheet ───────────────────────────────────────────────────────────────────────────────
# The book's content-plane CSS lives in the TRACKED, hand-owned `book/web-assets/mage-book.css`
# (frozen from the former inline CSS/_APPENDIX_V2_CSS strings at the C3 publish swap). The web
# emitter `book/book_mkdocs.py` composes the served sheet from that file plus the projected token
# segments (:root block, @font-face, dark remap) — see `_compose_css` there. The hand-rolled page
# shell those strings also styled (page()/toc_html chrome) is retired; the PDF path is Typst-native
# and never read this CSS.


def _chap_ref(c: dict) -> str:
    """The '§N.M' reference for a numbered section, or '' for front/back matter, the appendix, a
    chapter landing page (the chapter opener carries no section number), and the unnumbered in-chapter
    coda. The former GLOBAL sequential ordinal (`c["seq"]`, "Chapter 24") is retired: chapters are the
    8 top-level units; every N.M unit is a §section."""
    return ("" if c.get("is_matter") or c.get("is_appendix") or c.get("is_part_page")
            or c.get("is_appendix_divider") or c.get("is_coda")
            else f'§{c["part"]}.{c["chapter"]}')


def _pager_label(c: dict) -> str:
    ref = _chap_ref(c)
    prefix = f"{ref} · " if ref else ""
    return f'{prefix}{c["chapter_title"]}'


BOOK_INDEX_SLUG = "book-index"  # the autogenerated term index page (see build_index_page)
_FIGURES_GALLERY_SLUG = "figures"  # the autogenerated figures-only page (see build_figures_page)
_BIBLIOGRAPHY_SLUG = "bibliography"  # the end-of-book alphabetical bibliography (see build_bibliography_page)


def _chapter_nav(chapters: list[dict], idx: int) -> dict:
    """The per-page navigation for the page at `idx`, as a single left→right sequence:

        Table of contents « Beginning of chapter « Previous section │ THIS PAGE │ Next section » Next chapter » Index

    Backward controls fill the left zone, forward controls the right, the current page names the centre
    (a non-link). An unavailable target is OMITTED, not disabled — Table of contents and Index anchor the
    zone edges and never drop, so the skeleton stays stable while the inner pills (Beginning-of-chapter,
    Prev/Next-section, Next-chapter) come and go. Every page carries a real part number, so the same code path
    covers front-matter, body, back-matter, and appendices with no special-casing.

    Returns `{"back": [(label, href, aria)], "name": str, "fwd": [(label, href, aria)]}`.
    """
    cur = chapters[idx]
    first_of_part = next((c for c in chapters if c["part"] == cur["part"]), cur)
    back: list[tuple[str, str, str]] = []
    fwd: list[tuple[str, str, str]] = []
    # 1. Table of contents — always (the structural contents landing).
    back.append(("« Table of contents", "index.html", "Table of contents"))
    # 2. Beginning of chapter — only when not already on the chapter's first page (else it would self-link).
    if first_of_part["slug"] != cur["slug"]:
        back.append(("« Beginning of chapter", f'{first_of_part["slug"]}.html',
                     f'Beginning of {_part_label(cur)}'))
    # 3. Previous section — the strict reading-order predecessor (may cross a chapter boundary).
    if idx > 0:
        back.append(("« Previous section", f'{chapters[idx - 1]["slug"]}.html',
                     f'Previous section — {_pager_label(chapters[idx - 1])}'))
    # 5. Next section — the strict reading-order successor (may cross a chapter boundary).
    if idx + 1 < len(chapters):
        fwd.append(("Next section »", f'{chapters[idx + 1]["slug"]}.html',
                    f'Next section — {_pager_label(chapters[idx + 1])}'))
    # 6. Next chapter — the first later page whose top-level unit ("part" internally) differs.
    nxt_part = next((c for c in chapters[idx + 1:] if c["part"] != cur["part"]), None)
    if nxt_part:
        fwd.append(("Next chapter »", f'{nxt_part["slug"]}.html',
                    f'Next chapter — {_part_label(nxt_part)}'))
    # 7. Index — always (the alphabetised term index sits after the appendix).
    fwd.append(("Index »", f"{BOOK_INDEX_SLUG}.html", "Index of terms"))
    return {"back": back, "name": _pager_label(cur), "fwd": fwd}


def _render_chapnav(back: list[tuple[str, str, str]], name: str,
                    fwd: list[tuple[str, str, str]]) -> str:
    """Render one chapter-nav bar: a backward zone, the centred current-page name (a non-link `<span>`, so
    no empty-anchor html-validate risk), a forward zone. Shared by the in-order chapter pages and the
    generated pages (term index, figures gallery, bibliography). Each pill carries an explicit aria-label
    because the `«`/`»` glyphs read poorly aloud."""
    def pill(label: str, href: str, aria: str) -> str:
        return (f'<a href="{html.escape(href, quote=True)}" '
                f'aria-label="{html.escape(aria, quote=True)}">{html.escape(label)}</a>')
    back_html = "".join(pill(*t) for t in back)
    fwd_html = "".join(pill(*t) for t in fwd)
    name_html = (f'<span class="chapnav-here" title="{html.escape(_plain(name), quote=True)}">'
                 f'{inline(name)}</span>')
    return (f'<nav class="chapnav" aria-label="Book navigation">'
            f'<div class="chapnav-back">{back_html}</div>{name_html}'
            f'<div class="chapnav-fwd">{fwd_html}</div></nav>')


def _chapter_nav_html(chapters: list[dict], idx: int) -> str:
    nav = _chapter_nav(chapters, idx)
    return _render_chapnav(nav["back"], nav["name"], nav["fwd"])


def _static_nav_html(name: str, back_extra: list[tuple[str, str, str]] | None = None,
                     fwd_extra: list[tuple[str, str, str]] | None = None) -> str:
    """A fixed chapter-nav bar for the generated pages that sit outside the chapter reading order (term
    index, figures gallery, bibliography). Table of contents anchors the left, the page name centres, Index
    anchors the right; callers pass any page-specific extra pills."""
    back: list[tuple[str, str, str]] = [("« Table of contents", "index.html", "Table of contents")]
    back += back_extra or []
    fwd: list[tuple[str, str, str]] = list(fwd_extra or [])
    fwd.append(("Index »", f"{BOOK_INDEX_SLUG}.html", "Index of terms"))
    return _render_chapnav(back, name, fwd)


_ROADMAP_SVG_PATH = HERE / "assets" / "book-map.svg"


def _roadmap_nav_html(current_part: int) -> str:
    """The interactive book-roadmap on a Part landing page (WEB only). Reuses `assets/book-map.svg`:
    each numbered Part (1–6) becomes a native SVG `<a>` to its intro page; the CURRENT Part is a non-link,
    highlighted, `aria-current` node. No JS — the highlight is a build-time class, the links are plain
    `<a href>`. Carries NO caption and is caption-tier-exempt: it renders as a `<nav>` landmark, not a
    numbered `<figure>`. A visually-hidden fallback list carries real HTML links (reachability + the current
    Part named in text, so the SVG highlight needs no per-node "you are here" geometry)."""
    svg = _ROADMAP_SVG_PATH.read_text(encoding="utf-8")
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
    svg = re.search(r"<svg\b.*</svg>", svg, re.S).group(0)
    # Neutralize the intrinsic width/height so the viewBox drives responsive scaling (mirrors _figure_block).
    svg = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
    svg = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
    # Unique-suffix the shared ids so this nav SVG never collides with the static Figure 0.5-1 if a page ever
    # carries both (defensive; part-intro pages don't embed the figure today).
    svg = (svg.replace('id="bmTitle"', 'id="bmTitle-nav"').replace('id="bmDesc"', 'id="bmDesc-nav"')
              .replace('aria-labelledby="bmTitle bmDesc"', 'aria-labelledby="bmTitle-nav bmDesc-nav"')
              .replace('id="bm-ah"', 'id="bm-ah-nav"').replace('url(#bm-ah)', 'url(#bm-ah-nav)'))

    def decorate(mo: "re.Match[str]") -> str:
        n = int(mo.group("n"))
        inner = mo.group("inner")
        label = f'Chapter {n} — {_PART_TITLES.get(n, "")}'
        if n == current_part:
            # Non-link current node: emphasized class + aria-current (cue is stroke-weight + aria + the
            # fallback text — never color alone, per WCAG 1.4.1).
            return (f'<g id="bm-part-{n}" class="bm-part current" role="img" aria-current="page" '
                    f'aria-label="{html.escape(label + " (current chapter)", quote=True)}">{inner}</g>')
        return (f'<a href="part-{n}-intro.html" class="bm-part-link" role="link" '
                f'aria-label="{html.escape(label, quote=True)}">'
                f'<g id="bm-part-{n}" class="bm-part">{inner}</g></a>')

    svg = re.sub(r'<g id="bm-part-(?P<n>[1-8])" class="bm-part">(?P<inner>.*?)</g>', decorate, svg, flags=re.S)

    items: list[str] = []
    for n in sorted(p for p in _PART_TITLES if isinstance(p, int) and 0 < p < 9 and p not in _MATTER_PARTS):
        label = html.escape(f'Chapter {n} — {_PART_TITLES.get(n, "")}')
        if n == current_part:
            items.append(f'<li aria-current="page">{label} (current chapter)</li>')
        else:
            items.append(f'<li>{label}: <a href="part-{n}-intro.html">go to Chapter {n}</a></li>')
    fallback = '<ul class="visually-hidden roadmap-fallback">' + "".join(items) + "</ul>"
    return (f'<nav class="roadmap-nav" aria-label="Book roadmap — jump to a chapter">{svg}{fallback}</nav>')


def _part_label(c: dict) -> str:
    """The heading a top-level unit gets in the TOC / index. Front and back matter and the appendix name
    themselves; the numbered chapters (1-8, the former Parts) get 'Chapter N — Title'. Front matter
    (internal part 0) is unnumbered matter — its label is its own title, with no 'Chapter 0' prefix
    (there are eight chapters; matter carries no number)."""
    if c.get("is_appendix") or c.get("is_appendix_divider"):
        return c["part_title"]
    if c["part"] == 0:
        return c["part_title"]
    if c["part"] in _MATTER_PARTS or c.get("is_matter"):
        return c["part_title"]
    return f'Chapter {c["part"]} — {c["part_title"]}'


def _kicker_html(chapters: list[dict], idx: int, num_label: str) -> str:
    """The page-header kicker with both halves as navigation links: the 'Chapter N — Title' half jumps to
    that chapter's FIRST page (its beginning in reading order); the '§N.M' half jumps to the book
    Contents. The links keep the kicker's understated small-caps look (accent colour, underline on hover
    only — see the `.kicker a` CSS). Front/back matter and appendix pages carry only the chapter half."""
    c = chapters[idx]
    # A chapter landing page IS the chapter opener; its kicker names the chapter and links to the whole-book
    # Contents (there is no earlier page in the chapter to jump to). The H1 below already carries the title.
    if c.get("is_part_page"):
        return (f'<a href="index.html" aria-label="Book contents — jump to the table of contents">'
                f'Chapter {c["part"]}</a>')
    # The appendices mode-marker: a single small-caps kicker naming the reference section, linking to the
    # whole-book Contents (there is no earlier page in its group; the H1 below carries the section title).
    if c.get("is_appendix_divider"):
        return ('<a href="index.html" aria-label="Book contents — jump to the table of contents">'
                'Reference</a>')
    part_first = next((p for p in chapters if p["part"] == c["part"]), c)
    part_text = html.escape(_part_label(c))
    part_link = (
        f'<a href="{part_first["slug"]}.html" '
        f'aria-label="Beginning of {html.escape(_part_label(c), quote=True)}">{part_text}</a>'
    )
    if c.get("is_appendix") or c.get("is_matter"):
        # A matter page whose title IS its part label (the top-level Conclusion, whose sole page is
        # titled "Conclusion") would print the same word as eyebrow and H1; drop the kicker (the
        # header omits an empty kicker div) and let the title stand alone.
        if c.get("is_matter") and _part_label(c) == c["chapter_title"]:
            return ""
        return part_link
    # Numbered chapter — the second half links to the whole-book Contents (chapter list).
    chap_link = (
        f'<a href="index.html" aria-label="Book contents — jump to the table of contents">'
        f'{html.escape(num_label)}</a>'
    )
    return f'{part_link} &nbsp;::&nbsp; {chap_link}'


def _main_classes(appendix: bool = False, part_page: bool = False,
                  appendices_divider: bool = False) -> str:
    """The page wrap's class list — the CSS hooks the content plane keys on (the emitted web page
    carries them on a `div.wrap`; Material supplies the <main> landmark). D77: an appendix chapter
    page carries `wrap appendix` so its `<h1>` renders ALL CAPS; a Part divider carries `part-page`
    (the one bold title in the hierarchy); the appendices mode-marker carries `appendices-divider`."""
    cls = "wrap appendix" if appendix else "wrap"
    if part_page:
        cls += " part-page"
    if appendices_divider:
        cls += " appendices-divider"
    return cls




def _epigraph_html(part: int) -> str:
    """The Part-opener epigraph block for the first chapter of a numbered Part, or '' if none."""
    epi = _PART_EPIGRAPHS.get(part)
    if not epi:
        return ""
    quote, attr = epi
    return (
        f'<div class="part-epigraph">{inline(quote)}'
        f'<span class="attr">— {inline(attr)}</span></div>'
    )


# ─────────────────────────── Appendix — the pattern catalogue (GoF format) ───────────────────────────
# Generated at build time from the catalogue entry .md files, so the appendix stays in sync with the
# catalogue rather than duplicating its text. Each entry is re-projected into the classic Gang-of-Four
# Design-Patterns layout: Intent · Motivation · Applicability · Structure · Sample Code · Consequences ·
# Known Uses · Related Patterns. The Structure (a Mermaid diagram) and Sample Code slots are injected from
# a per-entry "fill" markdown under `appendix-fills/<role>/<slug>.md`, keyed by the catalogue entry slug;
# an entry with no fill falls back to a visible TODO note.

# role dir -> (display group name, ordering key). Mirrors INDEX.md's role grouping.
_APPENDIX_ROLES = [
    ("agent", "Agent"),
    ("models-bridge", "Models-bridge"),
    ("product", "Product"),
]

# GoF section label -> the catalogue section header prefix it is drawn from.
_SECTION_SOURCES = [
    ("Motivation", "Motivation"),
    ("Applicability", "Prerequisites"),
    ("Consequences", "Consequences"),
    ("Known Uses", "Known uses"),
    ("Related Patterns", "Related mechanisms"),
]

# Where the per-entry Structure + Sample Code fills live (tracked, so the CI build sees them). One file per
# catalogue entry, keyed by the entry's SLUG (the fill's filename stem matches the catalogue entry stem).
_FILLS_DIR = HERE / "appendix-fills"


def _extract_fill_slot(text: str, heading: str) -> str | None:
    """Return the markdown body of the fill's `### <heading>` section (through the next `### ` or EOF),
    stripped, or None if the section is absent. Preserves fenced blocks verbatim — the Structure fill is a
    ```mermaid block plus an accessible-description line; the Sample Code fill is framing prose plus a code
    block (or, for a policy control, a prose "no sample code" note with no fence)."""
    m = re.search(rf"^###\s+{re.escape(heading)}\s*$(.*?)(?=^###\s|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def _load_fill(role_dir: str, slug: str) -> dict[str, str | None]:
    """Load the Structure + Sample Code slots for one catalogue entry from its fill file, keyed by slug.
    Missing file or missing slot → None for that slot (the generator renders a TODO fallback)."""
    path = _FILLS_DIR / role_dir / f"{slug}.md"
    if not path.is_file():
        return {"structure": None, "sample": None}
    text = path.read_text(encoding="utf-8")
    return {
        "structure": _extract_fill_slot(text, "Structure"),
        "sample": _extract_fill_slot(text, "Sample Code"),
    }


def _entry_title(text: str, fallback: str) -> str:
    m = re.search(r"^# (.+)$", text, re.M)
    return m.group(1).strip() if m else fallback


def _entry_intent(text: str) -> str:
    """The `**Intent** — …` line (may wrap across lines up to the metadata card)."""
    m = re.search(r"\*\*Intent\*\* —\s*(.+?)(?:\n\n|\n\|)", text, re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def _entry_move(text: str) -> str | None:
    """The Move value (`constraint`/`sensor`/`package`) parsed from the entry's metadata card `| Move | … |`
    row — the `code`-spanned token, the same source the census reads. Returns None if the row is absent or
    carries no `code`-spanned value (so a mechanism with no Move simply gets no `package` marker)."""
    m = re.search(r"^\|\s*Move\s*\|(.+)$", text, re.M)
    if not m:
        return None
    token = re.search(r"`([a-z-]+)`", m.group(1))
    return token.group(1) if token else None


def _entry_enforcement(text: str) -> str | None:
    """The Enforcement value (`Soft`/`Hard`) parsed from the entry's metadata card `| Enforcement | … |`
    row — the bold `**Hard**` / `**Soft**` lead token. Feeds the Appendix-C brick metadata footer
    (role · family · Soft/Hard). Returns None when the row or the bold token is absent."""
    m = re.search(r"^\|\s*Enf(?:orcement)?\.?\s*\|(.+)$", text, re.M | re.I)
    if not m:
        return None
    token = re.search(r"\*\*(Hard|Soft)\*\*", m.group(1), re.I)
    return token.group(1).lower() if token else None


def _fold_wrapped_bullets(md: str) -> str:
    """Join a bullet's wrapped continuation lines onto the bullet line, so the book's simple list parser
    (which requires every line of a list block to start with `- `) sees one line per bullet. The catalogue
    entries wrap long bullets across lines; without folding they render as a paragraph."""
    out: list[str] = []
    for ln in md.splitlines():
        stripped = ln.strip()
        if out and stripped and not stripped.startswith(("- ", "#", "|", ">", "```")) \
                and out[-1].strip().startswith("- "):
            out[-1] = out[-1].rstrip() + " " + stripped
        else:
            out.append(ln)
    return "\n".join(out)


def _entry_section(text: str, prefix: str) -> str:
    """The markdown body of the `## <prefix>…` section (through the next `## `), stripped. Wrapped bullet
    continuation lines are folded so the book's list parser renders them as list items, not a paragraph."""
    lines = text.splitlines()
    body: list[str] = []
    capturing = False
    for ln in lines:
        if ln.startswith("## "):
            if capturing:
                break
            capturing = ln[3:].strip().startswith(prefix)
            continue
        if capturing:
            body.append(ln)
    return _fold_wrapped_bullets("\n".join(body).strip())


_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _rewrite_entry_links(md: str, entry_dir: pathlib.Path) -> str:
    """Rewrite relative `.md` links from a catalogue entry so they resolve from `book/*.html`. An
    entry-relative `foo.md` / `../fam/bar.md` becomes `../<repo-relative>.html`; absolute URLs and
    anchors are left alone. Keeps the appendix's cross-references live on the built site."""
    def repl(m: "re.Match[str]") -> str:
        label, url = m.group(1), m.group(2).strip()
        if url.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        anchor = ""
        if "#" in url:
            url, anchor = url.split("#", 1)
            anchor = "#" + anchor
        if not url.endswith(".md"):
            return m.group(0)
        try:
            target = (entry_dir / url).resolve().relative_to(ROOT.resolve())
        except ValueError:
            return m.group(0)  # points outside the repo — leave as-is
        tgt = target.as_posix()
        # `downloads/*.md` are raw assets shipped as `.md` (NOT rendered to `.html`) — keep the `.md`
        # extension, matching catalog.py's own link-rewrite rule; everything else points at rendered HTML.
        if "downloads/" in tgt:
            return f"[{label}](../{tgt}{anchor})"
        return f"[{label}](../{tgt[:-3]}.html{anchor})"
    return _MD_LINK_RE.sub(repl, md)


def _appendix_entries() -> list[dict]:
    """Read every catalogue entry .md → an ordered list of GoF-projected pattern records, grouped by role."""
    out: list[dict] = []
    for role_dir, group in _APPENDIX_ROLES:
        role_root = ROOT / role_dir
        if not role_root.is_dir():
            continue
        paths = sorted(role_root.glob("*/*.md"))
        for p in paths:
            text = p.read_text(encoding="utf-8")
            rel = p.relative_to(ROOT).as_posix()
            family = p.parent.name
            slug = p.stem
            sections = {label: _rewrite_entry_links(_entry_section(text, src), p.parent)
                        for label, src in _SECTION_SOURCES}
            out.append({
                "group": group,
                "role_dir": role_dir,
                "family": family,
                "slug": slug,           # the anchor id + the fill-lookup key
                "rel_md": rel,
                # link back to the rendered catalogue entry (two levels up from book/appendix-*.html to root)
                "catalogue_html": "../" + rel[:-3] + ".html",
                "name": _entry_title(text, p.stem),
                "intent": _rewrite_entry_links(_entry_intent(text), p.parent),
                "move": _entry_move(text),      # constraint | sensor | package | None — for the package marker
                "enforcement": _entry_enforcement(text),  # soft | hard | None — for the Appendix-C brick footer
                "sections": sections,
                "fill": _load_fill(role_dir, slug),
            })
    return out


# ─────────────────────────── Print-appendix projection: the flagship subset ───────────────────────────
# The PRINT appendix projects only the ~29 FLAGSHIP mechanisms; the WEB catalogue keeps all 83. The flagship
# set is DERIVED at build time from the curation signal already in the repo — catalogue-classification.json's
# `dispositions` (the keep-as-L2 canonical set) — plus a thin manifest that declares the deviations (a few
# print promotions, the entries represented in the intro/Part-5 instead of as pages). Nothing is deleted:
# every omitted pattern stays live on the web and reachable from the appendix's complete web-index.
_CLASSIFICATION_PATH = ROOT / "book-models" / "catalogue-classification.json"
_PRINT_MANIFEST_PATH = ROOT / "book-models" / "print-appendix-manifest.json"


def _load_classification() -> dict[str, dict[str, str]]:
    """Read catalogue-classification.json's `dispositions` → `{bare-slug: {"head": <token>, "parent": <name>}}`.
    `head` is the leading disposition token (`keep-as-L2` / `demote-to-L3-under` / `merge-into` / `lift-to-L1`
    / `move-to-book-case`); `parent` is the canonical pattern name the rest of the disposition names (the L2 a
    demoted/merged entry folds under — used for the web-index '· under <Canonical>' tag). Keyed by the bare
    entry slug (the path's last segment), the same key `build_appendix_chapters` filters on. Fail-loud if the
    file is missing (a projection with no curation signal is a bug, not a soft degrade — same contract as
    `_resolve_stack_members`)."""
    if not _CLASSIFICATION_PATH.is_file():
        raise SystemExit(f"print-appendix projection needs {_CLASSIFICATION_PATH} — it is missing")
    data = json.loads(_CLASSIFICATION_PATH.read_text(encoding="utf-8"))
    out: dict[str, dict[str, str]] = {}
    for full_slug, rec in data.get("dispositions", {}).items():
        disposition = (rec.get("disposition") or "").strip()
        head, _, rest = disposition.partition(" ")
        bare = full_slug.rsplit("/", 1)[-1]
        out[bare] = {"head": head, "parent": rest.strip()}
    return out


def _load_print_manifest(cls: dict[str, dict[str, str]] | None = None) -> dict:
    """Read print-appendix-manifest.json → the declared print-projection deviations (`print_promotions`,
    `intro_l1_principles`, `appendix_exclude`, `skill_recipe`, `stack_compression`). Validate every slug it
    lists names a real catalogue entry, so a typo fails the build loud rather than silently dropping or
    inventing a flagship. Fail-loud if the file is missing."""
    if not _PRINT_MANIFEST_PATH.is_file():
        raise SystemExit(f"print-appendix projection needs {_PRINT_MANIFEST_PATH} — it is missing")
    if cls is None:
        cls = _load_classification()
    data = json.loads(_PRINT_MANIFEST_PATH.read_text(encoding="utf-8"))
    for field in ("print_promotions", "intro_l1_principles", "appendix_exclude"):
        for slug in data.get(field, []):
            if slug not in cls:
                raise SystemExit(
                    f"print-appendix-manifest.json {field!r} lists {slug!r} — it matches no catalogue entry "
                    f"under agent/ · models-bridge/ · product/ (typo, or the entry was renamed)")
    return data


def _flagship_slugs() -> set[str]:
    """The bare slugs the PRINT appendix emits a page for: the keep-as-L2 canonical set (from the
    classification) UNION the manifest's `print_promotions`, MINUS its `appendix_exclude`. The default
    manifest yields 24 keep-as-L2 + 5 promotions = 29 (the excludes name entries already outside keep-as-L2,
    so they subtract nothing — they are a drift guard, not a reduction)."""
    cls = _load_classification()
    manifest = _load_print_manifest(cls)
    keep_as_l2 = {slug for slug, rec in cls.items() if rec["head"] == "keep-as-L2"}
    promotions = set(manifest.get("print_promotions", []))
    exclude = set(manifest.get("appendix_exclude", []))
    return (keep_as_l2 | promotions) - exclude


def _catalogue_web_url() -> str:
    """The published web catalogue's base URL, from repo-metadata.json's governed `pages_url` (the same
    identity `_recipe_web_url` reads). Falls back to a bare relative reference if the metadata is absent, so
    a checkout without it still builds. Used by the appendix web-index header to name where the full
    83-mechanism catalogue lives online."""
    meta_path = ROOT / "book-models" / "repo-metadata.json"
    if meta_path.is_file():
        pages_url = (json.loads(meta_path.read_text(encoding="utf-8")).get("pages_url") or "").rstrip("/")
        if pages_url:
            return pages_url
    return "index.html"


# Authored chapter links to an appendix pattern page: `](appendix-<a..e>-<slug>.html[#frag])`. The main
# narrative cross-references mechanisms by their in-book page; when a mechanism is non-flagship (its page is
# dropped from the print projection), the link is redirected to the live WEB catalogue entry — the SAME
# flagship→in-book / non-flagship→web rule the stack links and the web-index follow (uniformity, not a
# special case). The authored letter is the LEGACY location; under the value-ordered (v2) projection a
# flagship's page moved to Appendix B and a stack's to Appendix A, so the letter is re-mapped there (below).
# The `[a-e]` class also catches an authored stack link (`appendix-d-<stem>`) so the v2 re-lettering reaches it.
_APPENDIX_BODY_LINK_RE = re.compile(r"\(appendix-[a-e]-([a-z0-9-]+)\.html(?:#[^)]*)?\)")
_WEB_REDIRECT_CACHE: dict[str, str] | None = None


def _web_redirect_map() -> dict[str, str]:
    """`{slug: web-catalogue-URL}` for EVERY catalogue mechanism. The print appendix no longer emits a
    per-mechanism page (the Flagship-Mechanisms Part was retired in the apparatus restructure), so an
    authored `](appendix-b-<mechanism>.html)` cross-reference redirects to the live WEB entry uniformly —
    the flagship exclusion is dropped. Computed once from the entry records, then cached."""
    global _WEB_REDIRECT_CACHE
    if _WEB_REDIRECT_CACHE is None:
        _WEB_REDIRECT_CACHE = {rec["slug"]: rec["catalogue_html"]
                               for rec in _appendix_entries()}
    return _WEB_REDIRECT_CACHE


def _redirect_dropped_appendix_links(md: str) -> str:
    """Keep an authored `](appendix-<letter>-<slug>.html)` chapter cross-reference resolvable in whichever
    appendix projection this build renders. Three cases, checked in order:

    1. **Non-flagship mechanism** — the print appendix emits no page for it, so the link redirects to the live
       WEB catalogue entry in BOTH projections. Any `#fragment` is dropped (the web entry carries its own).
    2. **Flagship / stack under the value-ordered (v2) projection** — the mechanism's page moved: a flagship
       to Appendix B (`appendix-b-<slug>`), a stack to Appendix A (`appendix-a-<stem>`). The authored LEGACY
       letter is re-mapped to the v2 home so the link does not dangle after the cutover. The `#fragment` is
       dropped — the v2 flagship page is a compressed note whose anchors differ from the legacy GoF page.
    3. **Legacy projection** — the authored letter already IS the legacy location, so the link is left as-is.

    Every authored `appendix-<letter>-<slug>` target is a catalogue entry or a known stack stem (verified: the
    legacy build has zero dangling appendix links), so case 3's pass-through only ever fires for legacy."""
    redirect = _web_redirect_map()
    flagship = _flagship_slugs()
    def repl(m: "re.Match[str]") -> str:
        slug = m.group(1)
        web = redirect.get(slug)
        if web is not None:                       # (1) non-flagship mechanism → live web entry
            return f"({web})"
        if slug in _STACK_STEMS:                  # (2) stack link → its Appendix-A home page
            return f"(appendix-a-{slug}.html)"
        if slug in flagship:                      # flagship link → its Appendix-B home page
            return f"(appendix-b-{slug}.html)"
        return m.group(0)                         # (3) an unknown target is left as authored
    return _APPENDIX_BODY_LINK_RE.sub(repl, md)


# The eight GoF pattern elements, in canonical reading order. Structure's diagram leads the page (visual
# first); its `## Structure` heading still appears in canonical position, linking up to the diagram. The
# element TOC lists only the elements actually present on a given page.
_GOF_ELEMENTS = [
    "Intent",
    "Motivation",
    "Applicability",
    "Structure",
    "Sample Code",
    "Consequences",
    "Known Uses",
    "Related Patterns",
]


def _element_anchor(name: str) -> str:
    """The `{#el-<name>}` anchor slug for a GoF element heading, for the in-page element TOC to link to."""
    return "el-" + name.lower().replace(" ", "-")


# Per-page DISPLAY labels for GoF element headings that differ from the internal element key. The book has
# exactly one live system (DocAble), so the classic GoF "Known Uses" element reads as "Example use within
# DocAble" on the appendix pattern pages. The internal key stays "Known Uses" (it keys `_GOF_ELEMENTS`, the
# `sections` dict, and the `el-known-uses` anchor); only the rendered heading + element-TOC label change.
# The STANDALONE catalogue entry .md keeps "Known uses" — "within DocAble" would dangle there — so this
# remap lives ONLY in the book-appendix rendering.
_ELEMENT_DISPLAY = {
    "Known Uses": "Example use within DocAble",
}


def _element_label(el: str) -> str:
    """The reader-facing heading/TOC label for a GoF element on a book-appendix pattern page."""
    return _ELEMENT_DISPLAY.get(el, el)


def _pattern_elements_present(rec: dict, for_print: bool = False) -> list[str]:
    """Which of the eight GoF elements this pattern page renders. Intent and Structure are always present
    (Structure falls back to a visible TODO); the five catalogue-sourced slots appear only when the entry
    carries that section. Sample Code is always shown on the WEB, but DROPPED in the print/PDF projection
    (`for_print=True`) — code blocks are the least-useful printed-reference content, so the print appendix
    compresses by omitting them while the pattern prose ships in full (the web build keeps them)."""
    present: list[str] = []
    for el in _GOF_ELEMENTS:
        if el == "Intent":
            if rec["intent"]:
                present.append(el)
        elif el == "Structure":
            present.append(el)  # always shown (diagram fill or a TODO fallback)
        elif el == "Sample Code":
            if not for_print:
                present.append(el)  # web keeps it; print drops it (compression, D25)
        elif rec["sections"].get(el):
            present.append(el)
    return present


def _appendix_pattern_page_md(rec: dict, stack_membership: dict[str, list[tuple[str, str]]] | None = None,
                              for_print: bool = False) -> str:
    """One pattern rendered as a WHOLE PAGE of GoF-layout markdown. The pattern NAME is the page `<h1>`
    (from the chapter dict's `chapter_title`), so this body emits no leading `#`/`##` name heading — it
    leads with the Structure diagram (visual first), then an in-page table of contents of the elements
    present, then the eight elements as `## ` (h2) headings in canonical order. External `#<slug>` links
    still resolve: the slug anchor rides on the projection note. The Structure diagram is rendered at the
    top; its `## Structure` heading sits in canonical position and links back up to the diagram.

    When `stack_membership` maps this mechanism's slug to one or more stacks, a derived 'Part of these
    stacks: …' line is emitted under the projection note (member→stack back-links, single-sourced from the
    same `role:<slug>` tokens as the forward links). A mechanism in no stack gets no such line."""
    fill = rec.get("fill") or {}
    safe = rec["name"].replace('"', "'")
    present = _pattern_elements_present(rec, for_print)
    parts: list[str] = []

    # 1. VISUAL FIRST — the Structure diagram (or its TODO fallback) leads the page, under the header. The
    #    canonical `## Structure` heading (below, in element order) carries the `#el-structure` anchor both
    #    the element TOC and the reader use to return here.
    parts += [f"*The Structure of {safe} — its shape at a glance:*", ""]
    if fill.get("structure"):
        parts += [fill["structure"], ""]
    else:
        parts += [f"[FILL IN: a Structure diagram for *{safe}* is not yet authored.]", ""]

    # 2. PROJECTION NOTE — provenance link back to the live catalogue entry.
    src_note = (f'*Projected from the catalogue entry [{rec["family"]} / {rec["name"]}]'
                f'({rec["catalogue_html"]}).*')
    parts += [src_note, ""]

    # 2b. STACK BACK-LINKS — if this mechanism is a member of one or more stacks, tell the reader so and
    #     link into each stack's Appendix-D page. Derived from the same `role:<slug>` tokens as the forward
    #     links (single-sourced); a mechanism in no stack gets no line (absence reads as 'stands alone').
    memberships = (stack_membership or {}).get(rec["slug"], [])
    if memberships:
        links = ", ".join(f"[{title}]({page_slug}.html)" for title, page_slug in memberships)
        parts += [f"**Part of these stacks:** {links}", ""]

    # The FIRST present element's heading carries the pattern's page-level `{#slug}` anchor (so external
    # `#<slug>` deep-links and any old figure fragments still land on this page); every other element gets
    # its `#el-<name>` anchor. The element TOC links to whichever id each element's heading actually bears.
    anchor_for = {}
    for i, el in enumerate(present):
        anchor_for[el] = rec["slug"] if i == 0 else _element_anchor(el)

    # 3. ELEMENT TOC — a short in-page list linking each element heading present on the page.
    toc_items = " · ".join(f"[{_element_label(el)}](#{anchor_for[el]})" for el in present)
    parts += [f"**On this page:** {toc_items}", ""]

    # 4. THE ELEMENTS — canonical order, each an `## ` (h2) heading carrying its TOC/legacy anchor.
    for el in _GOF_ELEMENTS:
        if el not in present:
            continue
        head = f"## {_element_label(el)} {{#{anchor_for[el]}}}"
        if el == "Intent":
            parts += [head, "", "**Intent** — " + rec["intent"], ""]
        elif el == "Structure":
            parts += [head, "", "The Structure diagram appears at the top of this page.", ""]
        elif el == "Sample Code":
            parts += [head, ""]
            if fill.get("sample"):
                parts += [fill["sample"], ""]
            else:
                parts += [f"[FILL IN: a Sample Code snippet for *{safe}* is not yet authored.]", ""]
        else:
            parts += [head, "", rec["sections"][el], ""]
    return "\n".join(parts).strip()


# The rewired mechanism-map figure lives beside the book pages so its chip links resolve at book depth.
_BOOK_FIGURE_NAME = "catalogue-figure.html"


# One-line human display name per family DIRECTORY, for the opening-page contents headings. Falls back to a
# title-cased dir name for a family not listed here (so a new family folder still renders, un-prettified).
_FAMILY_DISPLAY = {
    "context-and-dispatch": "Context & dispatch substrate",
    "gates-and-merge-train": "Gates & merge-train",
    "mediators-and-resource-locks": "Mediators & resource locks",
    "lifecycle-and-observability": "Lifecycle & observability",
    "governance-doc-controls": "Governance-doc controls",
    "system-models": "System models",
    "canonical-models-and-seams": "Canonical models & seams",
    "validation-and-conformance": "Validation & conformance",
    "regression-tests": "Regression tests",
    "provenance-and-attribution": "Provenance & attribution",
    "repair-vocabulary": "Repair vocabulary",
}


# ─────────────────────────── Appendix D — Mechanism Stacks ───────────────────────────
# A "stack" is a package of mechanisms that travel together, attached to a concept (the MBSE stack, the
# self-operations stack, …). Each stack is authored as a markdown file under `appendix-stacks/`, holding a
# `### Concept` frame, a `### Mandatory members` list, and a `### Complementary members` list. Member
# bullets reference a catalogue mechanism by a `role:<entry-slug>` token, which the builder resolves to a
# live link into that mechanism's Appendix A/B/C pattern page (with its numbered locator prepended).

_STACKS_DIR = HERE / "appendix-stacks"

# The slug that heads Appendix D's Part — the stacks front-door page.
_APPENDIX_STACKS_OPENING_SLUG = "appendix-stacks"

# Stack files in reading order → (page-slug stem, display title). Each becomes one D.N page; the opening
# front-door page (D's chapter 0) precedes them. A file listed here but absent on disk is skipped.
_STACKS: list[tuple[str, str]] = [
    # The seven reference engineering stacks, each authored as a two-page synthesis (R56 restructure
    # 260813): capability · composition diagram (the overview_figure SVG) · constituent MOVES table · why
    # those guarantees travel together · web-catalogue deep-dive footer. Reading order runs Model Coherence
    # → Assurance / Auditable Transformation → Observe → React → Governance Conversion, with Resource
    # Mediation + Context Delivery presented as independently useful (source §4). Titles carry no "A.N"
    # locator — `locator_heading=True` on the v2 call injects it ("A.1 Model Coherence"). A.8 "Composing a
    # Stack" is a hand-authored TAIL page appended after these, NOT a `_STACKS` entry, so `stack_count`
    # (and the flagship model's `expected_stacks:7`) stay honest.
    ("model-coherence-stack", "Model Coherence"),
    ("assurance-stack", "Assurance"),
    ("auditable-transformation-stack", "Auditable Transformation"),
    ("observe-react-stack", "Observe → React"),
    ("resource-mediation-stack", "Resource Mediation"),
    ("governance-conversion-stack", "Governance Conversion"),
    ("context-delivery-stack", "Context Delivery"),
]


_STACK_MEMBER_RE = re.compile(r"\brole:([a-z0-9-]+)\b")

# Cross-stack prose links name a sibling stack page by stem (`appendix-<letter>-<stem>.html`). The stack pages
# render under `D` in the legacy projection and `A` in the value-ordered one, so a hand-authored letter would
# rot in one projection. This rewrites the letter of any link whose stem is a KNOWN stack stem to the letter
# the current build renders stacks under — one authored form, correct in both projections.
_STACK_STEMS = frozenset(stem for stem, _t in _STACKS)
_CROSS_STACK_LINK_RE = re.compile(r"appendix-[ad]-([a-z0-9-]+)\.html")


def _normalize_cross_stack_links(md: str, low: str) -> str:
    """Rewrite `appendix-[ad]-<stem>.html` → `appendix-<low>-<stem>.html` for every KNOWN stack stem, so a
    cross-stack reference resolves whether the stacks render under `d` (legacy) or `a` (value-ordered)."""
    def repl(m: "re.Match[str]") -> str:
        stem = m.group(1)
        return f"appendix-{low}-{stem}.html" if stem in _STACK_STEMS else m.group(0)
    return _CROSS_STACK_LINK_RE.sub(repl, md)


def _stack_membership_index(page_letter: str = "d") -> dict[str, list[tuple[str, str]]]:
    """Invert the stack membership relation: `{member-slug: [(stack-title, stack-page-slug), …]}`. Derived
    from the same `role:<slug>` tokens `_resolve_stack_members` resolves — the ONE source of stack
    membership — so the forward links (stack→member) and these back-links (member→stack) can never disagree.
    Only stack files present on disk contribute; a member appearing in no stack simply gets no entry (the
    caller then emits no 'Part of these stacks' line, which reads as 'stands alone').

    `page_letter` is the appendix letter the stack pages render under — `d` in the legacy projection
    (`appendix-d-<stem>`), `a` in the value-ordered v2 projection (`appendix-a-<stem>`). Default keeps the
    legacy slug scheme."""
    index: dict[str, list[tuple[str, str]]] = {}
    for stem, title in _STACKS:
        path = _STACKS_DIR / f"{stem}.md"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        seen: set[str] = set()
        for m in _STACK_MEMBER_RE.finditer(text):
            slug = m.group(1)
            if slug in seen:               # a member listed twice in one stack counts once for that stack
                continue
            seen.add(slug)
            index.setdefault(slug, []).append((title, f"appendix-{page_letter}-{stem}"))
    return index


def _resolve_stack_members(md: str, page_by_slug: dict[str, dict]) -> str:
    """Replace each `role:<entry-slug>` token in a stack file with a live link to that mechanism. A stack
    still names ALL of its members; the link's DESTINATION follows the print/web split:

    - **A FLAGSHIP member** (a mechanism with a page in this print appendix) links IN-BOOK, prefixed by its
      numbered locator — `role:pdf-model` → `[Appendix C - 3. PdfModel](appendix-c-pdf-model.html)`.
    - **A NON-FLAGSHIP member** (a valid entry the print appendix omits) links to its WEB catalogue page,
      marked `(online)` — `role:office-models` → `[Office Models (online)](../product/…/office-models.html)`.

    An unknown slug (matching NO catalogue entry) stays a build-loud error — it catches a typo before it
    ships a bare `role:foo` string. `page_by_slug` maps entry slug → the ordered pattern record for ALL 83
    entries; a flagship record carries `page_slug` / `appendix_letter` / `appendix_num`, a non-flagship one
    carries only `name` / `catalogue_html`, so the record's shape IS the flagship signal."""
    def repl(m: "re.Match[str]") -> str:
        slug = m.group(1)
        rec = page_by_slug.get(slug)
        if rec is None:
            raise SystemExit(
                f"appendix stack references unknown mechanism slug 'role:{slug}' — it matches no "
                f"catalogue entry under agent/ · models-bridge/ · product/")
        if "appendix_num" in rec:  # flagship — an in-book pattern page exists
            label = f"Appendix {rec['appendix_letter']} - {rec['appendix_num']}. {rec['name']}"
            return f"[{label}]({rec['page_slug']}.html)"
        # non-flagship but valid — link to the live web catalogue entry, marked (online)
        return f"[{rec['name']} (online)]({rec['catalogue_html']})"
    return _STACK_MEMBER_RE.sub(repl, md)


def _load_opening(path: pathlib.Path, **subs: str) -> str:
    """Read an authored appendix front-door `.md` (the B1/B2 lift): the reader-facing opening prose lives in
    the manuscript, not in this build tool, so a manuscript editor sees and revises it in place. Fail-loud on
    a missing file — the same contract as the token passes — then substitute any `{{name}}` fragment tokens
    (a computed census count, a model-projected list, or the governed catalogue URL) the framing prose slots
    in. The result is stripped, matching the `opening_prose.strip()` the front-door builder applies."""
    if not path.is_file():
        raise SystemExit(f"appendix opening prose missing: {path}")
    text = path.read_text(encoding="utf-8").strip()
    for name, value in subs.items():
        text = text.replace("{{" + name + "}}", value)
    return text


def build_hand_authored_appendix(
    part: int, *,
    letter: str,
    part_name: str,
    opening_slug: str,
    opening_prose: str,
    content_dir: pathlib.Path,
    pages_source: list[tuple[str, str]],
    locator_figs: bool = False,
    locator_heading: bool = False,
    opening_extras_md: str = "",
    front_only: bool = False,
    single_deck: bool = False,
    page_body_fn: "Callable[[str, str, int], str] | None" = None,
) -> list[dict]:
    """Build a hand-authored appendix Part's chapter records: one opening front-door page (chapter 0), then
    one page per present-on-disk content file (`<letter>.1`, `<letter>.2`, …). This is the single scaffold the
    Mechanism-Stacks, Skill-Recipe, and Operator's-Reference appendices share — one Part, the pager chain, and
    the index locator machinery — so the book's TOC/pager/index render each with no special-casing. Returns []
    if no content files are present.

    Parameters letter and shape the Part: `letter`/`part_name` form the `Appendix <letter> — <part_name>`
    title; `opening_slug`/`opening_prose` give the front-door page its stable slug and body; `content_dir`
    plus `pages_source` (a `[(stem, title)]` list) supply the per-page content, filtered to files present on
    disk. `locator_figs` (v2) stamps each record a `fig_prefix` (`<letter>` on the front-door, `<letter>.<i>`
    per page) so figures number monotonically off the reader-facing locator (D80); left off, `fig_prefix` is
    unset and figures keep the `<part>.<chapter>` numbering. `opening_extras_md` appends extra front-door prose
    (joined with a blank line, stripped) — the value-ordered stacks opening carries the capability lens there.
    `front_only` appends the front-door page and stops (the recipe's print-pointer mode drops its content
    page). `page_body_fn(raw, stem, i)` transforms each page's raw markdown; the default folds wrapped bullets
    (stacks overrides it to resolve member tokens + cross-stack links + the inline legend)."""
    pages = [(stem, title) for stem, title in pages_source
             if (content_dir / f"{stem}.md").is_file()]
    if not pages:
        return []

    low = letter.lower()
    chapters: list[dict] = []
    part_title = f"Appendix {letter} — {part_name}"
    fold = page_body_fn or (lambda raw, stem, i: _fold_wrapped_bullets(raw.strip()))

    # OPENING FRONT-DOOR PAGE — heads the Part (chapter 0, sorts before every content page). In single_deck
    # mode it is the ONLY page: every content file is inlined under the opening prose (each card carries its
    # own heading), so the whole appendix reads as one deck — the Field Guide's six-team-cards shape.
    opening_body = opening_prose.strip()
    if opening_extras_md.strip():
        opening_body = opening_body + "\n\n" + opening_extras_md.strip()
    if single_deck:
        cards = [fold((content_dir / f"{stem}.md").read_text(encoding="utf-8"), stem, i)
                 for i, (stem, _t) in enumerate(pages, start=1)]
        opening_body = opening_body + "\n\n" + "\n\n".join(cards)
    opening: dict = {
        "slug": opening_slug,
        "part": part,
        "part_title": part_title,
        "chapter": 0,
        "chapter_title": part_title,
        "body_md": opening_body,
        "is_appendix": True,
        "mermaid": False,
    }
    if locator_figs:
        opening["fig_prefix"] = letter
    chapters.append(opening)

    if front_only or single_deck:
        return chapters

    # ONE PAGE PER CONTENT FILE — <letter>.1, <letter>.2, … in listed order. The heading form is either the
    # generated-looking "Appendix <letter> - <i>. <title>" (legacy default) or the clean locator "<letter>.<i>
    # <title>" ("D.1 The Operator's Dashboard") when `locator_heading` is set — currently only the Operator's
    # Reference (App-D) opts in, so the other hand-authored appendices keep their form. The back-of-book index
    # locator (`_index_ref_label`) parses BOTH forms.
    for i, (stem, title) in enumerate(pages, start=1):
        raw = (content_dir / f"{stem}.md").read_text(encoding="utf-8")
        heading = f"{letter}.{i} {title}" if locator_heading else f"Appendix {letter} - {i}. {title}"
        rec: dict = {
            "slug": f"appendix-{low}-{stem}",
            "part": part,
            "part_title": part_title,
            "chapter": i,                       # sorts after the front-door's chapter 0
            "chapter_title": heading,
            "body_md": fold(raw, stem, i),
            "is_appendix": True,
            "mermaid": False,
        }
        if locator_figs:
            rec["fig_prefix"] = f"{letter}.{i}"  # D80: figures number "Figure <letter>.<i>-N", monotonic
        chapters.append(rec)
    return chapters


def build_stack_chapters(part: int, page_by_slug: dict[str, dict],
                         letter: str = "D", part_name: str = "Mechanism Stacks",
                         locator_figs: bool = False, inline_legend: bool = False,
                         locator_heading: bool = False,
                         opening_extras_md: str = "") -> list[dict]:
    """Build the Mechanism-Stacks chapter records: one opening front-door page (chapter 0), then one page per
    stack (D.1, D.2, …), via the shared hand-authored-appendix scaffold. `page_by_slug` resolves each stack's
    `role:<slug>` member tokens to links into the flagship pattern pages. Returns [] if no stack files are
    present.

    `letter`/`part_name` letter the appendix: `D`/`Mechanism Stacks` in the legacy projection, `A`/`MAGE
    Engineering Stacks` in the value-ordered v2 projection (where the stacks lead the appendix). `locator_figs`
    (v2 only) stamps each page a `fig_prefix` for D80 monotonic figure numbering; the legacy path leaves it
    unset, so the default projection stays byte-identical. `locator_heading` (v2 only) renders the clean
    "A.<i> <title>" page heading ("A.1 Model Coherence") rather than the legacy "Appendix A - <i>. <title>".
    `opening_extras_md` (v2 only) carries the vendor-agnostic note onto the front-door (the capability map is
    authored directly in `_opening.md`; the nine-capability taxonomy and dependency figure were removed in
    the R56 restructure); the legacy projection leaves it ""."""
    low = letter.lower()

    def _stack_body(raw: str, stem: str, i: int) -> str:
        body = _resolve_stack_members(_fold_wrapped_bullets(raw.strip()), page_by_slug)
        body = _normalize_cross_stack_links(body, low)   # cross-stack refs follow the current letter (d/a)
        if inline_legend:
            # Restructure sub-wave 2: splice the linked legend under the overview figure + append the anchored
            # inline-part subsections the legend targets (stub treatments; authored in a later sub-wave).
            body = _inject_stack_legend(body, stem, letter, i)
        return body

    return build_hand_authored_appendix(
        part, letter=letter, part_name=part_name,
        opening_slug=_APPENDIX_STACKS_OPENING_SLUG,
        opening_prose=_load_opening(_STACKS_DIR / "_opening.md"),
        content_dir=_STACKS_DIR, pages_source=_STACKS,
        locator_figs=locator_figs, locator_heading=locator_heading,
        opening_extras_md=opening_extras_md,
        page_body_fn=_stack_body)


# APPENDIX E — How to Write a Skill. Hand-authored, like the stacks Part (Appendix D): a front-door page
# whose prose lives here, then one authored markdown page under `appendix-skill-recipe/`. No catalogue
# projection — the recipe is a reference the author wrote, not a mechanism map.
_SKILL_RECIPE_DIR = HERE / "appendix-skill-recipe"

# The slug that heads Appendix E — the recipe front-door page.
_APPENDIX_SKILL_RECIPE_OPENING_SLUG = "appendix-skill-recipe"

# The authored content pages under the front-door → (page-slug stem, display title). Chapter 1 (Theory)
# states the recipe; Chapter 2 (Applying the Recipe) runs it three times. Absent-on-disk files are skipped,
# so the front-door alone still renders if a content file is missing.
_SKILL_RECIPE_PAGES: list[tuple[str, str]] = [
    ("theory", "Theory"),
    ("applying-the-recipe", "Applying the Recipe"),
]


def _recipe_web_url(letter: str = "e") -> str:
    """The absolute web URL of the full recipe page in the published web edition — for the print pointer.
    Built from repo-metadata.json's `pages_url` (the governed Pages identity); falls back to a bare page
    reference if the metadata is absent. `letter` is the appendix letter the recipe renders under — `e`
    legacy, `d` in the value-ordered v2 projection — so the pointer targets the page the build actually
    emits (`appendix-<letter>-<stem>.html`)."""
    meta_path = ROOT / "book-models" / "repo-metadata.json"
    stem = _SKILL_RECIPE_PAGES[0][0] if _SKILL_RECIPE_PAGES else "the-recipe"
    page_ref = f"appendix-{letter}-{stem}.html"
    if meta_path.is_file():
        pages_url = (json.loads(meta_path.read_text(encoding="utf-8")).get("pages_url") or "").rstrip("/")
        if pages_url:
            return f"{pages_url}/book/{page_ref}"
    return page_ref


def build_skill_recipe_chapters(part: int, for_print: bool = False,
                                letter: str = "E", locator_figs: bool = False) -> list[dict]:
    """Build the How-to-Write-a-Skill chapter records: one front-door page (chapter 0) whose prose is authored
    inline, then one page per authored content file under `appendix-skill-recipe/` (E.1, …). Mirrors the
    stacks Part: a hand-authored appendix Part, rendered by the existing pager/TOC/index machinery with no
    catalogue projection. Every record carries `is_appendix: True`, so it renders with no special-casing.
    Returns [] if no content files are present (the front-door alone is not emitted without its content).

    `letter` is the appendix letter — `E` legacy, `D` in the value-ordered v2 projection (where the recipe
    trails the brick catalog). The front-door slug stays `appendix-skill-recipe` (the stable target of
    narrative `[appendix: appendix-skill-recipe]` cross-references) regardless of letter; only the content
    page slug follows the letter (`appendix-<letter>-<stem>`). `locator_figs` (v2) stamps `fig_prefix` for
    D80 monotonic figure numbering; legacy leaves it unset (byte-identical figure numbers).

    When the print manifest sets `skill_recipe == "pointer"` AND this is the print/PDF projection
    (`for_print=True`), the recipe collapses to the front-door alone plus a one-paragraph pointer to the full
    recipe online — the content page is dropped from print. The WEB build (`for_print=False`) always keeps
    the full recipe, so the pointer's target stays live."""
    # Filter here (not just in the helper) so pointer mode can name the first present page in its online link.
    pages = [(stem, title) for stem, title in _SKILL_RECIPE_PAGES
             if (_SKILL_RECIPE_DIR / f"{stem}.md").is_file()]
    if not pages:
        return []

    pointer_mode = for_print and _load_print_manifest().get("skill_recipe") == "pointer"
    extras = ""
    if pointer_mode:
        # One-paragraph online pointer appended to the front-door; the content page is then dropped from print.
        extras = (
            "**The full recipe — its three steps grounded in the three self-\\* skills — lives in the "
            f"web edition of this book:** [{pages[0][1]}]({_recipe_web_url(letter.lower())}). Open it there "
            "to read each step worked through in full."
        )

    return build_hand_authored_appendix(
        part, letter=letter, part_name="How to Write a Skill",
        opening_slug=_APPENDIX_SKILL_RECIPE_OPENING_SLUG,
        opening_prose=_load_opening(_SKILL_RECIPE_DIR / "_opening.md"),
        content_dir=_SKILL_RECIPE_DIR, pages_source=_SKILL_RECIPE_PAGES,
        locator_figs=locator_figs, opening_extras_md=extras, front_only=pointer_mode)


# APPENDIX — Field Guide. Hand-authored reference cards for the six industry organizations the book studies. Unlike
# the multi-page hand-authored appendices (stacks/recipe/operators), the field guide reads as ONE deck: a
# single front-door page carries the opening prose plus the five team cards, each an H3 section that leads
# with its neutral hand-SVG. The cards are authored reference prose traced to Section 6.6 plus public company
# record — no catalogue projection, no data-derived card model, ZERO operator-card rows.
_FIELD_GUIDE_DIR = HERE / "appendix-field-guide"

# The slug that heads the Field Guide appendix — its front-door page. Letter-independent (the stable target
# of narrative `[appendix: appendix-field-guide]` cross-references), mirroring the other hand-authored
# appendices; the letter is resolved at build from the `part_title`.
_APPENDIX_FIELD_GUIDE_OPENING_SLUG = "appendix-field-guide"

# The five team cards, in deck order (kind order). Each is one authored `.md` under the front-door dir; an
# absent-on-disk file is skipped, so the opening alone still renders. Uber is the deep exemplar of the
# fifth kind (a durable environment around a replaceable reasoner); GitLab shares that kind as the cited
# sibling in Uber's card and §5.5, so it has no card of its own. The Docker card was RETIRED on 260923 with
# the Docker case, the Zenseact card was retired on 261103, so the appendix presents exactly the six-organization corpus §5.3 reconstructs.
_FIELD_GUIDE_TEAMS: list[str] = ["cloudflare", "spotify", "shopify", "siemens", "uber"]


def build_field_guide_chapters(part: int, letter: str = "G", locator_figs: bool = False) -> list[dict]:
    """Build the Field Guide appendix: ONE front-door page (chapter 0) whose body is the opening prose plus
    the five team cards concatenated as `### <Team>` H3 sections. The five read as one deck under a single
    opening — the shape the card template authored — rather than as one page per team. Every card leads with
    its `<!-- figure: -->` neutral hand-SVG; figures number `Figure <letter>-N` off the locator when
    `locator_figs` is set. Returns [] if no card files are present.

    Delegates to `build_hand_authored_appendix` in `single_deck` mode — the ONE parameterized hand-authored
    appendix builder the stacks / skill-recipe / operator's-reference / model-reference appendices also use,
    so a change to the pager/TOC/index scaffold holds for every hand-authored appendix at once (no bespoke
    field-guide copy). The cards carry their own headings; `single_deck` inlines them under the opening."""
    return build_hand_authored_appendix(
        part, letter=letter, part_name="Field Guide",
        opening_slug=_APPENDIX_FIELD_GUIDE_OPENING_SLUG,
        opening_prose=_load_opening(_FIELD_GUIDE_DIR / "_opening.md"),
        content_dir=_FIELD_GUIDE_DIR, pages_source=[(t, t) for t in _FIELD_GUIDE_TEAMS],
        locator_figs=locator_figs, single_deck=True)


# APPENDIX C — Model Reference. A compact teaching pattern-book, not a per-model catalogue: seven sections
# (C.1 "Reading the Reference" on the front-door, then C.2–C.8) that show the representative FORMS a model
# takes — structure and boundaries, behavior and ownership, execution and placement, measurement,
# documentation and provenance, joining views, and the representation→authority seam. Collapsed from the
# earlier 17 per-model reference cards (round-54). Hand-authored like the stacks / recipe / operators
# appendices — routed through build_hand_authored_appendix, no bespoke builder. Page slugs are net-new
# `appendix-c-<section>` stems (none collides with a catalogue `<model>-model` slug); the front-door slug
# stays letter-independent (`appendix-models`). Narrative cross-refs use title-based `[appendix:]` tokens,
# so the reader-facing C.n locator numbering never has to be cited.
_MODELS_DIR = HERE / "appendix-models"
# Part-V Evidence Ledger (fork G7): a dedicated home for Part V's raw count tables — the support-ratio
# lines-of-code, the per-path churn, and the running control-growth counts — kept out of the narrative
# chapters so those read as prose. Distinct from the appendix-d dashboard cards (metric panels) and the
# appendix-models model reference; a lookup surface for the counts behind Part V's curves. Hand-authored,
# routed through the shared appendix builder like the Model Reference; a stub the assembly wave fills.
_EVIDENCE_LEDGER_DIR = HERE / "appendix-evidence-ledger"
_APPENDIX_EVIDENCE_LEDGER_OPENING_SLUG = "appendix-evidence-ledger"
_EVIDENCE_LEDGER_PAGES: list[tuple[str, str]] = [
    ("evidence-tables", "The Evidence Tables"),
]
_APPENDIX_MODELS_OPENING_SLUG = "appendix-models"
_MODEL_PAGES: list[tuple[str, str]] = [
    ("structure-and-boundaries",      "Structure and Boundaries"),
    ("behavior-and-ownership",        "Behavior and Ownership"),
    ("execution-and-placement",       "Execution and Placement"),
    ("measurement",                   "Measurement"),
    ("documentation-and-provenance",  "Documentation and Provenance"),
    ("joining-views",                 "Joining Views Around a Scenario"),
    ("representation-to-authority",   "From Representation to Enforcement"),
]

# APPENDIX B — Engineering Moves. Hand-authored worked examples: one page per recurring engineering
# problem and the transferable MOVE that addresses it, each realized through two materially different
# mechanisms (problem → move → two realizations). Routed through the shared hand-authored appendix builder
# like the Model Reference — no bespoke builder. The front-door opening carries the C.0 prose + the
# problem→move overview map (Figure B.0-1); content-page slugs are `appendix-b-<move>`.
_ENGINEERING_MOVES_DIR = HERE / "appendix-engineering-moves"
_APPENDIX_ENGINEERING_MOVES_OPENING_SLUG = "appendix-b-engineering-moves"
_ENGINEERING_MOVES_PAGES: list[tuple[str, str]] = [
    ("make-fact-authoritative",       "Make One Source Authoritative"),
    ("derive-dont-copy",              "Derive; Don't Copy"),
    ("check-correspondence",          "Keep Representation and Reality in Correspondence"),
    ("derive-the-obligation-set",     "Derive What Must Be Assured"),
    ("put-authority-where-legible",   "Enforce Where the Property Becomes Legible"),
    ("close-the-action-surface",      "Close the Action Surface"),
    ("deliver-knowledge-at-decision", "Deliver Knowledge Where the Decision Occurs"),
    ("carry-cause-with-consequence",  "Make Cause Travel with Consequence"),
    ("externalize-judgment",          "Externalize Recurring Operational Judgment"),
    ("make-dependencies-queryable",   "Make Hidden Dependencies Queryable"),
]

# APPENDIX H — Configuring MAGE Across the Product Lifecycle. Hand-authored conceptual appendix: MAGE's
# DIFFERENTIAL adoption across five recurring engineering activities, each a distinct PARAMETERIZATION of
# Modeling / Alignment / autonomous reasoning / determinization (front-door _opening.md carries the intro;
# H.1 "One Product…" is the first content page — so the overview figure numbers H.1-1 and Table H.1-1
# lands there — then Discovery, Engineering & Realization, Product Mgmt & Maintenance, Operations &
# Incidents, Assurance & Compliance, Differential Adoption, and the local-to-connected GEE close). Routed
# through the shared hand-authored appendix builder like the Model Reference; content-page slugs are
# `appendix-h-<stem>`.
_PRODUCT_LIFECYCLE_DIR = HERE / "appendix-product-lifecycle"
_APPENDIX_PRODUCT_LIFECYCLE_OPENING_SLUG = "appendix-product-lifecycle"
_PRODUCT_LIFECYCLE_PAGES: list[tuple[str, str]] = [
    ("one-product-several-surfaces",                        "One Product, Several Engineering Surfaces"),
    ("product-discovery",                                   "Product Discovery"),
    ("engineering-and-realization",                         "Engineering & Realization"),
    ("product-management-and-maintenance",                  "Product Management & Maintenance"),
    ("operations-and-incidents",                            "Operations & Incident Response"),
    ("assurance-and-compliance",                            "Assurance & Compliance"),
    ("differential-adoption",                               "Differential Adoption"),
    ("from-local-mage-to-the-product-gee",                  "From Local MAGE to the Product GEE"),
    ("engineering-capital-across-time-and-space",           "Engineering Capital Across Time and Space"),
]

# APPENDIX G — Adopting GenAI in an Organization. A practice appendix: how an organization moves from
# individual assistance to bounded delegation by engineering the environment around the reasoner
# (Modeling / Alignment / governance conversion at organizational scale), closing with a 10-step adoption
# procedure. Front-door _opening.md carries the intro; the first content page (From Assistance to
# Delegation) carries the new Figure G.1-1 and the reused-figures recap panel. Content-page slugs are
# `appendix-g-<stem>`. Sits at the end of the A–G "use and extend MAGE" band (after F).
_ADOPTING_GENAI_DIR = HERE / "appendix-adopting-genai"
_APPENDIX_ADOPTING_GENAI_OPENING_SLUG = "appendix-adopting-genai"
_ADOPTING_GENAI_PAGES: list[tuple[str, str]] = [
    ("from-assistance-to-delegation",     "From Assistance to Delegation"),
    ("engineering-the-environment",       "From Context Engineering to a Governed Environment"),
    ("learning-from-delegated-work",      "Learning from Delegated Work"),
    ("expanding-delegation",              "Expanding Delegation"),
    ("organizational-adoption",           "Organizational Adoption"),
    ("a-practical-adoption-procedure",    "A Practical Adoption Procedure"),
]

# APPENDIX — Crazy Ideas. A TEMPORARY holding area for material carved out of Part 6 as outside the book's
# core argument but worth keeping as research-paper seeds (front-door _opening.md carries the editorial-status
# note; I.1 "Commodity Intelligence as an Experimental Instrument for Software Engineering" from the removed
# §6.3.5, I.2 "Model Induction from Realized Work" from the removed §6.5.5 — which also re-homes the relocated
# model-induction figure — and I.3 "Model-Based Agentic Engineering Beyond Software" recovering the removed
# §6.5.9 idea). Wired as a normal hand-authored appendix so it stays reachable; it is expected to be CUT before
# publication. Appended LAST so it re-letters no earlier appendix. Content-page slugs are `appendix-i-<stem>`.
_CRAZY_IDEAS_DIR = HERE / "appendix-crazy-ideas"
_APPENDIX_CRAZY_IDEAS_OPENING_SLUG = "appendix-crazy-ideas"
_CRAZY_IDEAS_PAGES: list[tuple[str, str]] = [
    ("experimental-substrate", "Commodity Intelligence as an Experimental Instrument for Software Engineering"),
    ("model-induction",        "Model Induction from Realized Work"),
    # I.3 — recovered 261014 from the removed §6.2.x "Development completeness" (added 549aca37e,
    # deleted 65645cfe7 when the Part VI renumber removed the whole host file). Parked here rather than
    # re-homed in Part VI or VII: it proposes a new measurement axis and argues the field should adopt
    # it, which is a position-paper move, not a claim the book needs. NIER-paper material.
    ("development-completeness", "Development Completeness as a Second Axis of Openness"),
]


# APPENDIX D — Operator's Reference. Hand-authored, like the stacks Part and the skill recipe: a front-door
# page whose opening prose lives here, then one authored markdown page per operational reference card under
# `appendix-operators-reference/`. No catalogue projection — these are reference surfaces the author keeps at
# the bench, not a mechanism map. A worked workflow precedes the Operator's Dashboard; later
# editions add lifecycle / conversion / decision-heuristic cards as further pages in `_OPERATORS_REFERENCE_PAGES`.
_OPERATORS_REFERENCE_DIR = HERE / "appendix-operators-reference"

# The slug that heads Appendix D — the reference front-door page. Letter-independent (the stable target of
# narrative `[appendix: appendix-operators-reference]` cross-references), mirroring `appendix-skill-recipe`.
_APPENDIX_OPERATORS_REFERENCE_OPENING_SLUG = "appendix-operators-reference"

# The authored content pages under the front-door → (page-slug stem, display title). The Operator's Dashboard
# leads the card deck after the worked workflow; absent-on-disk files are skipped.
_OPERATORS_REFERENCE_PAGES: list[tuple[str, str]] = [
    # Worked reference, not an operator card; keep before the card deck so its page-span bounds stay intact.
    ("a-worked-factory-workflow", "A Worked Factory Workflow"),
    ("operators-dashboard", "The Operator's Dashboard"),
    # The operator-card deck (Appendix-D). One card = one page; the deck is declared in
    # book-models/operator-cards.json and its evidence-resolution gate is BLOCKING in `catalog.py validate`.
    # The Daily Operator Review leads the sensed cards so the deck teaches its own loop
    # (Dashboard -> Daily Review -> specialist cards -> Doctrine). This print order MUST match the
    # operator-cards.json `cards[]` order in lockstep — the page-span sensor derives each card's page bound
    # from the NEXT card in json order, so a reorder here without the same move there stales the sensor.
    # The physical deck runs Orient -> Diagnose -> Act -> Certify. The Brownfield Migration Drill is a page
    # (not a deck card, so it is absent from operator-cards.json); it sits in the Act job after Governance
    # Conversion and before Brownfield Progress.
    ("daily-review", "Daily Operator Review"),
    ("system-health", "System Health"),
    ("model-health", "Representation Health"),   # slug kept (Path A); display title retitled
    ("human-judgment", "Human Judgment"),
    ("engineering-capital", "Engineering Capital"),
    ("governance-conversion", "Governance Conversion"),
    ("from-drifted-wiki-to-trusted-model", "Brownfield Migration Drill"),
    ("brownfield-progress", "Brownfield Progress"),
    ("release-readiness", "Release Readiness"),
    ("evidence-quality", "Evidence Quality"),
    ("operating-doctrine", "Operating Doctrine"),
]


def build_operators_reference_chapters(part: int, for_print: bool = False,
                                       letter: str = "D", locator_figs: bool = False) -> list[dict]:
    """Build the Operator's-Reference chapter records: one front-door page (chapter 0) whose prose is authored
    inline, then one page per authored content card under `appendix-operators-reference/` (D.1, …). Mirrors
    `build_skill_recipe_chapters`: a hand-authored appendix Part rendered by the existing pager/TOC/index
    machinery with no catalogue projection. Every record carries `is_appendix: True`. Returns [] if no content
    cards are present (the front-door alone is not emitted without content).

    `letter` is the appendix letter — `D` in the value-ordered v2 projection (the Operator's Reference sits
    before the skill recipe). The front-door slug stays `appendix-operators-reference` (the stable target of
    `[appendix: appendix-operators-reference]` cross-references) regardless of letter; the content-card slug
    follows the letter (`appendix-<letter>-<stem>`). `locator_figs` (v2) stamps `fig_prefix` for D80 monotonic
    figure numbering (`D`, then `D.1`)."""
    chapters = build_hand_authored_appendix(
        part, letter=letter, part_name="Operator's Reference",
        opening_slug=_APPENDIX_OPERATORS_REFERENCE_OPENING_SLUG,
        opening_prose=_load_opening(_OPERATORS_REFERENCE_DIR / "_opening.md"),
        content_dir=_OPERATORS_REFERENCE_DIR, pages_source=_OPERATORS_REFERENCE_PAGES,
        locator_figs=locator_figs, locator_heading=True)

    # Explicit card membership prevents a new prose section with the same stem
    # (for example governance-conversion) from being mistaken for a printed card.
    with (ROOT / "book-models/operator-cards.json").open(encoding="utf-8") as handle:
        card_ids = {card["card-id"] for card in json.load(handle)["cards"]}
    for chapter in chapters:
        stem = chapter["slug"].removeprefix(f"appendix-{letter.lower()}-")
        if stem in card_ids:
            chapter["operator_card_id"] = stem
    return chapters


def _family_order_from_index() -> dict[str, int]:
    """Read the family ordering from the census (`INDEX.md`) at build time, so the appendix order can't
    drift from it. Parses each `## <N>. <name>` census heading, then the `[family folder](<role>/<dir>/)`
    link in the section that follows, yielding `{family-dir: N}`. Falls back to an empty map (families then
    sort alphabetically) if `INDEX.md` is absent or unparseable — a soft degrade, not a build failure."""
    index_md = ROOT / "INDEX.md"
    if not index_md.is_file():
        return {}
    text = index_md.read_text(encoding="utf-8")
    order: dict[str, int] = {}
    current_n: int | None = None
    heading_re = re.compile(r"^##\s+(\d+)\.\s")
    folder_re = re.compile(r"\[family folder\]\((?:agent|models-bridge|product)/([^/)]+)/\)")
    for line in text.splitlines():
        hm = heading_re.match(line)
        if hm:
            current_n = int(hm.group(1))
            continue
        if current_n is not None:
            fm = folder_re.search(line)
            if fm:
                order.setdefault(fm.group(1), current_n)
                current_n = None
    return order


def _family_display(family_dir: str) -> str:
    """The human display name for a family directory — from the curated map, else a title-cased dir name."""
    return _FAMILY_DISPLAY.get(family_dir) or family_dir.replace("-", " ").title()


def _appendix_counts(ordered: list[dict]) -> dict[str, int]:
    """The live compositional counts the front-door framing cites — computed at build time from the same
    sources the census reads, so they cannot drift. `package_count`: entries whose Move is `package` (the
    per-card Move value, the census's own source); `mechanism_count`: the census total (the entry count);
    `stack_count`: the length of `_STACKS`. Only stack files present on disk are counted (mirrors what the
    stacks Part actually renders)."""
    present_stacks = sum(1 for stem, _t in _STACKS if (_STACKS_DIR / f"{stem}.md").is_file())
    # `flagship_count`: entries that carry an in-book pattern page (the ~29 the print appendix projects,
    # marked by `appendix_num` set in build_appendix_chapters); `web_only_count`: the census remainder that
    # stays online-only. `mechanism_count` remains the full census (a catalogue fact, not a print fact) so
    # the front-door's 'in print / online' framing can cite all three.
    flagship_count = sum(1 for rec in ordered if "appendix_num" in rec)
    return {
        "package_count": sum(1 for rec in ordered if rec.get("move") == "package"),
        "mechanism_count": len(ordered),
        "flagship_count": flagship_count,
        "web_only_count": len(ordered) - flagship_count,
        "stack_count": present_stacks,
    }


def _appendix_contents_md(ordered: list[dict]) -> str:
    """The opening page's text table of contents, in census-map hierarchy: an `### ` (h3) heading per target
    (Agent / Models-bridge / Product), a `#### ` (h4) sub-heading per family, and a linked bullet list of
    the family's patterns under it. `ordered` is the already role/family-ordered pattern-record list; each
    record carries the page slug the pattern renders at, plus its per-appendix locator (`appendix_letter`,
    `appendix_num`) set by `build_appendix_chapters`, so the bullet reads `Appendix A - 1. <name>`. A
    mechanism whose Move is `package` carries a small inline `package` marker, so a reader sees which
    entries bundle their own sensors without leaving the list; a standalone atom carries no marker (absence
    reads as 'stands alone', which is correct)."""
    cls = _load_classification()
    parts: list[str] = [
        "## Reference: every mechanism",
        "",
        # The split header (§4): the print appendix prints the 29 flagship patterns in full; all 83 live on
        # the web. A flagship row links to its page in this appendix; a web-only row links to its live
        # catalogue entry, marked (online). The URL is the governed Pages identity, so it cannot drift.
        f"**The {len([r for r in ordered if 'appendix_num' in r])} flagship patterns are printed in full "
        f"below; all {len(ordered)} mechanisms — including these — are online in the web catalogue at "
        f"[{_catalogue_web_url()}]({_catalogue_web_url()}/).** A flagship row links to its page in this "
        "appendix; a web-only mechanism links to its live catalogue entry, marked *(online)*.",
        "",
    ]
    # Families per role, so a role that owns EXACTLY ONE family suppresses its lone `#### <family>`
    # sub-heading — a single sub-heading under a role is an only-child outline smell (a lone `#### System
    # models` under `### Models-bridge`), so fold its bullets directly under the `### <role>` heading. This
    # hardens the generator against the same shape if any future role collapses to one family.
    families_by_group: dict[str, set] = {}
    for rec in ordered:
        families_by_group.setdefault(rec["group"], set()).add(rec["family"])
    single_family_groups = {g for g, fams in families_by_group.items() if len(fams) == 1}
    last_group: str | None = None
    last_family: str | None = None
    for rec in ordered:
        if rec["group"] != last_group:
            # A blank line before each role heading (after the first) closes the previous role's last
            # bullet list, so `### <role>` starts its own block instead of merging into the last bullet.
            if last_group is not None:
                parts += [""]
            parts += [f"### {rec['group']}", ""]
            last_group, last_family = rec["group"], None
        if rec["family"] != last_family:
            # A blank line BEFORE each family sub-heading closes the previous family's bullet list, so the
            # heading starts its own block instead of lazy-continuing the last bullet (the old run-on). Each
            # family is its own `#### ` sub-heading; its mechanisms follow as a proper bulleted list — UNLESS
            # this role owns a single family, in which case the lone sub-heading is suppressed (only-child).
            if last_family is not None:
                parts += [""]
            if rec["group"] not in single_family_groups:
                parts += [f"#### {_family_display(rec['family'])}", ""]
            last_family = rec["family"]
        marker = " `package`" if rec.get("move") == "package" else ""
        if "appendix_num" in rec:
            # FLAGSHIP — an in-book pattern page; link there, prefixed by its A-N locator.
            locator = f"Appendix {rec['appendix_letter']} - {rec['appendix_num']}."
            parts += [f"- {locator} [{rec['name']}]({rec['page_slug']}.html){marker}"]
        else:
            # NON-FLAGSHIP — omitted from print, live on the web; link to the catalogue entry, mark (online),
            # and (when known) tag the canonical L2 it folds under so the reader keeps the map's hierarchy.
            parent = cls.get(rec["slug"], {}).get("parent", "")
            under = f" · under {parent}" if parent else ""
            parts += [f"- [{rec['name']} (online)]({rec['catalogue_html']}){marker}{under}"]
    return "\n".join(parts).strip()


# ─────────────────────────── Appendix projection: the value-ordered A/B/C/D set ───────────────
# The shipped edition (web + PDF) is the value-ordered restructure: A MAGE Engineering Stacks · B Flagship
# Mechanisms (one Part, role subsections, monotonic B.N) · C Mechanism Catalog (C.1/C.2/C.3 brick grid) ·
# D Operator's Reference · E How to Write a Skill. "A Theory of MAGE" is no longer an appendix — it was
# relocated to a numbered main-text chapter. Figure numbers derive monotonically off the A.X / B.N locator.
# The legacy role-ordered v1 projection (and its `ADA_APPENDIX_V2` env toggle) was retired after the cutover.


# The two appendix-Part dividers — synthetic mode-marker pages that head the two appendix Parts, giving the
# appendices a conceptual hierarchy (the reader leaves the argument and enters the reference manual, split by
# purpose). Part I (Practice) sits immediately BEFORE Appendix A; Part II (Evidence) immediately BEFORE
# Appendix G. Neither is a numbered Part (the appendix parts sit above the numbered ones); the `is_appendix_divider` flag routes each
# to its own distinct rendering on both surfaces (web: `.appendices-divider`; PDF: a level-1 bookmark PARENT,
# so A–F nest under Part I and G–H under Part II). Each takes its own part number, one below the appendix it
# precedes, so it heads its own TOC/index group and PDF bookmark-parent divider page. Per-record `subtitle`
# (two Parts, two subtitles).
_APPENDICES_PART1_SLUG = "appendix-part-1-practice"
_APPENDICES_PART1_TITLE = "Appendix Part I — Practice"
_APPENDICES_PART1_SUBTITLE = "Using and Extending MAGE"
_APPENDICES_PART2_SLUG = "appendix-part-2-evidence"
_APPENDICES_PART2_TITLE = "Appendix Part II — Evidence"
_APPENDICES_PART2_SUBTITLE = "The Empirical Record"
_APPENDICES_DIVIDER_SLUGS = (_APPENDICES_PART1_SLUG, _APPENDICES_PART2_SLUG)


def _appendices_divider_record(part: int, slug: str, title: str, subtitle: str, body_filename: str) -> dict:
    """A synthetic appendix-Part mode-marker record. Shaped like a chapter record so the pager / TOC / index
    machinery renders it, but flagged `is_appendix_divider` so every number-suppression and styling site treats
    it as its own distinct page — a level-1 PDF-bookmark parent for the appendices that follow it (until the
    next divider). `subtitle` is carried per-record (two Parts, two subtitles)."""
    return {
        "slug": slug,
        "part": part,
        "part_title": title,
        "chapter": 0,
        "chapter_title": title,
        "subtitle": subtitle,
        "body_md": _load_opening(HERE / body_filename),
        "is_appendix_divider": True,
        "mermaid": False,
    }


def build_appendix_chapters(next_part: int, for_print: bool = False) -> list[dict]:
    """Assemble the two published appendices for every output surface.

    The retired appendix helpers remain available to catalogue/research consumers.
    Publication membership comes only from _PUBLISHED_APPENDICES; neither legacy
    Practice/Evidence divider is inserted into the reading order.
    """
    recs = _build_appendix_chapters_v2(next_part, for_print)
    # Resolve the authored-token vocabulary in every appendix body. The appendix builders assemble
    # body_md from authored .md WITHOUT the chapter parse chain (parse_chapter is the numbered-chapter
    # path), so appendix prose is resolved here — this is the single entry every caller (web, print,
    # glossary) routes through, so the appendix inherits the same resolution as the chapters in every
    # projection. Routes through the SHARED chain, not the cross-reference pass alone: resolving a
    # subset here is what shipped a literal `{{commits_per_week}}` to the published evidence-ledger
    # page while the LaTeX surface rendered its value (261106).
    metrics = _load_metrics()
    for rec in recs:
        if rec.get("body_md"):
            rec["body_md"] = apply_token_passes(rec["body_md"], metrics)
    return recs


#: The terminal book-object apparatus, in reading order: the Colophon first (the traditional making-of note),
#: then About-the-Author last. Bare-slug files under `book/backmatter/` — not discovered by the chapter regex.
_BACKMATTER_ORDER = ("colophon.md", "about-the-author.md")
_BACKMATTER_DIR = "backmatter"
_BACKMATTER_PART_TITLE = "Back Matter"


def build_backmatter_chapters(next_part: int) -> list[dict]:
    """The terminal book-object apparatus (Colophon, then About-the-Author), appended AFTER the appendices —
    the mirror of `build_appendix_chapters`. Reads the two authored files from `book/backmatter/`. Both share
    ONE part number (`next_part`), so a single 'Back Matter' divider / PDF-bookmark parent heads the pair;
    they differ only by within-part chapter number (1, 2), and are flagged `is_matter` (unnumbered — no
    'Chapter N' kicker). The bare filenames carry no `N.M-` prefix, so they are not discovered by
    `_discover_chapters`; `parse_chapter` tolerates a prefix-free name when called directly (the
    `_PART_CHAP_RE` gate lives in discovery, not here)."""
    metrics = _load_metrics()
    out: list[dict] = []
    for i, name in enumerate(_BACKMATTER_ORDER):
        rec = parse_chapter(HERE / _BACKMATTER_DIR / name, next_part, i + 1, metrics)
        rec["is_matter"] = True
        rec["part_title"] = _BACKMATTER_PART_TITLE
        # Floats number off the page's VISIBLE identity, not the internal part counter: the synthetic
        # back-matter part number ("21") appears nowhere on the page, so "Table 21.1-1" reads as an
        # arbitrary ordinal. "Table Colophon-1" resolves against what the reader can see (the page
        # title), in every edition — the same visible-locator rule the appendix `fig_prefix` follows.
        if name == "colophon.md":
            rec["fig_prefix"] = "Colophon"
        out.append(rec)
    return out


# ═══════════════════════ Appendix v2 render mechanisms (restructure sub-wave 2) ════════════════
# Three build-generated render paths land here, each with an HTML + a Typst
# projection (the Typst twins live in book_typst.py and CALL these helpers for their data):
#   1. the linked constituent LEGEND under a stack's overview figure (Appendix A, §13.5);
#   2. the keep-together NOTE block wrapper (Appendix B, §13.6 — a Typst-only guarantee, inert in HTML);
#   3. the constraint-driven BRICK GRID packer (Appendix C, §14).
# The prose the mechanisms frame (A constituent treatments, B note bodies, C three-sentence summaries) is
# authored in the later assembly sub-waves; this wave renders honest stub/placeholder content so a flag-ON
# build succeeds with no orphans.

_FLAGSHIP_STACK_PATH = ROOT / "book-models" / "flagship-stack.json"
_BRICK_LAYOUT_PATH = ROOT / "book-models" / "brick-layout.json"
_BRICK_FITNESS_PATH = ROOT / "book-models" / "brick-fitness.json"
_BRICK_SUMMARIES_PATH = ROOT / "book-models" / "brick-summaries.json"
# The two CURATED Appendix-C metadata models (R3 applicability + R4 primary-concern). Every other brick chip
# is DERIVED: enforcement from the entry card Enf. row (`_note_enforcement_map`), and the technique/instance
# spine (`kind`, `abstract_name`, `parent_technique`, `advanced_examples`) from the classification model's
# dispositions (`_technique_spine`). `brick-metadata.json` also holds the ~10 `domain_specific` slugs.
_BRICK_APPLICABILITY_PATH = ROOT / "book-models" / "brick-applicability.json"
_BRICK_METADATA_PATH = ROOT / "book-models" / "brick-metadata.json"
_GLYPH_ASSET_DIR = HERE / "assets"
# Authored compressed Appendix-B notes (restructure sub-wave 4a prototype). One `<slug>.md` per flagship that
# has been compressed to a keep-together Flagship-Mechanism note; a flagship without one falls back to the full
# GoF pattern page. Each authored note carries the `note-spread`/`note-fold` keep-together directives (§13.6).
_APPENDIX_NOTES_DIR = ROOT / "book" / "appendix-notes"

# ── The per-note DERIVED metadata box + judgment lead-in (Appendix B, R5 + R2) ─────────────────────────
# Every Appendix-B note opens with its one-line engineering judgment (the lead — teach judgment, not
# mechanics) and a compact five-field metadata box (Role · Family · Used in stacks · Enforcement · Related
# mechanisms). BOTH are DERIVED at build time from sources the catalogue already holds true, so the box can
# never drift from the catalogue it summarizes:
#   Role / Family     — the validated census (the entry's role folder + its INDEX family heading);
#   Enforcement        — the INDEX `Enf.` column (census-validated equal to the entry card; carries the
#                        combined `Soft·Hard`, which the entry-card lead-token parser flattens);
#   Used in stacks     — reverse-mapped from the flagship-stack model's `parts[].slug` (7 notes belong to no
#                        stack → `—`);
#   Related mechanisms — parsed from the entry's own `## Related mechanisms` section (tight relations first);
#   the judgment       — the note-judgments model's `one_line` (the R7 distinctness-linted source of truth).
_NOTE_JUDGMENTS_PATH = ROOT / "book-models" / "note-judgments.json"
_FLAGSHIP_STACK_DECLARED_PATH = ROOT / "book-models" / "flagship_stack_declared.json"

# Enf.-column value (may carry a parenthetical qualifier, e.g. `Hard (signal)`) → the README's three-value
# vocabulary. The qualifier is dropped; the box shows the bare Hard / Soft / Soft·Hard.
_ENF_QUALIFIER_RE = re.compile(r"\s*\(.*\)\s*$")
# Related-mechanisms bullet: a bold `**Tag**` or italic `*Tag (qualifier)*` lead, an em-dash/hyphen, then the
# first markdown link to the sibling entry.
_RELATED_BULLET_RE = re.compile(
    r"^-\s+(?:\*\*(?P<t1>[^*]+)\*\*|\*(?P<t2>[^*]+)\*)\s*[—-]\s*\[(?P<label>[^\]]+)\]\((?P<href>[^)]+)\)")
# The "tight" relations shown first in the box (the entry's own section carries the complete set).
_RELATED_TIGHT_ORDER = ("Counterpart", "Sibling", "Enabler", "Consumer")
_RELATED_BOX_CAP = 4


@functools.lru_cache(maxsize=1)
def _note_judgments() -> dict:
    """`{slug: {judgment, one_line, foundational, distinct_from?}}` from the hand-authored note-judgments
    model. Empty when the file is absent (the note then renders with no lead-in — a soft degrade, never a
    build failure). The R7 distinctness lint (`catalog.py validate`) guards the model's shape."""
    if not _NOTE_JUDGMENTS_PATH.is_file():
        return {}
    return json.loads(_NOTE_JUDGMENTS_PATH.read_text(encoding="utf-8")).get("judgments", {})


@functools.lru_cache(maxsize=1)
def _family_title_map() -> dict[str, str]:
    """`{family-folder: human INDEX heading}` — e.g. `context-and-dispatch` → `Context & dispatch substrate`.
    Parsed from INDEX.md: each `## N. <Title>` heading is followed by a `[family folder](<role>/<folder>/)`
    link, so the one validated census yields the box's Family label. The renderer strips the leading number."""
    out: dict[str, str] = {}
    idx = ROOT / "INDEX.md"
    if not idx.is_file():
        return out
    title = None
    for ln in idx.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##\s+\d+\.\s+(.+)$", ln)
        if m:
            title = m.group(1).strip()
        fm = re.search(r"\[family folder\]\([a-z-]+/([a-z-]+)/\)", ln)
        if fm and title:
            out[fm.group(1)] = title
    return out


@functools.lru_cache(maxsize=1)
def _note_enforcement_map() -> dict[str, str]:
    """`{entry-slug: Hard|Soft|Soft·Hard}` from INDEX.md's census `Enf.` column (validated equal to each
    entry's metadata card). A trailing qualifier (`Hard (signal)`) is dropped to the bare three-value
    vocabulary the README defines. The INDEX column is preferred over the entry-card lead token because it
    carries the combined `Soft·Hard` verbatim."""
    out: dict[str, str] = {}
    idx = ROOT / "INDEX.md"
    if not idx.is_file():
        return out
    for ln in idx.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|") or ".md)" not in ln:
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue
        lm = re.search(r"\[([a-z0-9-]+)\.md\]", cells[6])
        if lm:
            out[lm.group(1)] = _ENF_QUALIFIER_RE.sub("", cells[5]).strip()
    return out


@functools.lru_cache(maxsize=1)
def _slug_to_stacks() -> dict[str, list[str]]:
    """`{part-slug: [stack name, …]}` reverse-mapped from the hand-authored flagship-stack model's
    `stacks[].parts[].slug`. A note whose slug matches no `parts[].slug` is absent (the box renders `—`); a
    note in two stacks lists both. One index, built once, joined by slug — no field authored twice."""
    out: dict[str, list[str]] = {}
    if not _FLAGSHIP_STACK_DECLARED_PATH.is_file():
        return out
    data = json.loads(_FLAGSHIP_STACK_DECLARED_PATH.read_text(encoding="utf-8"))
    for stack in data.get("stacks", []):
        name = stack.get("name", "")
        for part in stack.get("parts", []):
            slug = part.get("slug")
            if slug and name:
                out.setdefault(slug, []).append(name)
    return out


def _note_related_box(rec: dict) -> str:
    """The box's `Related mechanisms` cell — parsed from the entry's own `## Related mechanisms` section
    (the source `catalog.py` already validates for REL_TAG membership + link integrity), tight relations
    first, capped at four, each rendered `*Tag:* [Name](entry.html)` so the box teaches the NATURE of each
    link, not just its existence. The entry's own section carries the complete set. `—` when the entry links
    no siblings."""
    section = rec.get("sections", {}).get("Related Patterns", "") or ""
    names = _slug_name_map()
    parsed: list[tuple[str, str, str]] = []  # (base-tag, name, href)
    for ln in section.splitlines():
        m = _RELATED_BULLET_RE.match(ln.strip())
        if not m:
            continue
        lead = (m.group("t1") or m.group("t2") or "").strip()
        base = re.sub(r"\s*\(.*\)\s*$", "", lead).strip().rstrip(":")
        href = m.group("href").strip()
        tgt_slug = pathlib.PurePosixPath(href.split("#", 1)[0]).stem
        name = names.get(tgt_slug) or m.group("label").strip()
        parsed.append((base, name, href))
    if not parsed:
        return "—"

    def _rank(tag: str) -> int:
        return _RELATED_TIGHT_ORDER.index(tag) if tag in _RELATED_TIGHT_ORDER else len(_RELATED_TIGHT_ORDER)

    ordered = sorted(range(len(parsed)), key=lambda i: (_rank(parsed[i][0]), i))
    picks = [parsed[i] for i in ordered[:_RELATED_BOX_CAP]]
    return "; ".join(f"*{tag}:* [{name}]({href})" for tag, name, href in picks)


def _note_metadata_box_md(rec: dict) -> list[str]:
    """The DERIVED five-field metadata box for one Appendix-B note, as markdown-table lines (rendered as the
    catalogue's headerless metadata-card style). Role/Family from the census, Enforcement from the INDEX
    `Enf.` column, Used-in-stacks reverse-mapped from the flagship-stack model, Related parsed from the
    entry's own section. Every field derives from a source the catalogue already holds true."""
    slug = rec["slug"]
    role = rec.get("group", "—")
    family = _family_title_map().get(rec.get("family", ""), rec.get("family", "—"))
    enforcement = _note_enforcement_map().get(slug, "—")
    stacks = _slug_to_stacks().get(slug, [])
    used_in = "; ".join(stacks) if stacks else "—"
    related = _note_related_box(rec)
    # Applicability (Universal | Common | Specialized) — how broadly the mechanism applies. Read from the
    # hand-authored note-judgments model (completeness held by lint_note_judgments); the completeness lint
    # guarantees every note carries it, so the "—" fallback is never reached on a well-formed model.
    applicability = (_note_judgments().get(slug, {}) or {}).get("applicability", "—")
    return [
        "| | |",
        "|---|---|",
        f"| **Role** | {role} |",
        f"| **Family** | {family} |",
        f"| **Used in stacks** | {used_in} |",
        f"| **Enforcement** | {enforcement} |",
        f"| **Applicability** | {applicability} |",
        f"| **Related mechanisms** | {related} |",
    ]


_NOTE_SPREAD_RE = re.compile(r"<!--\s*note-spread:\s*(\d+)\s*-->")


def _appendix_b_note_md(rec: dict, stack_membership: "dict | None", for_print: bool) -> str:
    """One Appendix-B Flagship-Mechanism note body. When an authored compressed note exists at
    `book/appendix-notes/<slug>.md`, splice a provenance line + the authored Note-contract body — Intent
    first, then problem · mechanism · engineering consequences · implementation seam · known limitations —
    which carries the `note-spread` (and, for a two-page note, the `note-fold`) directive the Typst
    keep-together wrapper reads (§13.6). A flagship with NO authored note falls back to the full GoF pattern
    page, so the un-compressed flagships keep rendering until their notes are authored in the fan-out wave.

    THE MEASURED LAYOUT RULE (sub-wave 4a page-budget prototype): the Structure figure (the fill's Mermaid)
    leads the note ONLY on a two-page note (`note-spread: 2`). A one-page note is text-only — the figure plus
    Intent plus the five contract sections overflows a single page (measured at 102–122% of the page budget),
    so a 1pp note carries the prose and defers the picture to the mechanism's Appendix-C brick and its online
    entry. Figure ⟺ spread:2: the figure sits in the fold's first panel, where a two-page note has the room."""
    note_path = _APPENDIX_NOTES_DIR / f"{rec['slug']}.md"
    if not note_path.is_file():
        return _appendix_pattern_page_md(rec, stack_membership, for_print)
    body = note_path.read_text(encoding="utf-8").strip()
    m = _NOTE_SPREAD_RE.search(body)
    spread = int(m.group(1)) if m else 1
    fill = rec.get("fill") or {}
    safe = rec["name"].replace('"', "'")
    lead: list[str] = []
    # The note LEADS with its one-line engineering judgment (R2 — teach judgment, not mechanics), drawn from
    # the distinctness-linted note-judgments model. A note with no modeled judgment simply gets no lead-in.
    judgment = (_note_judgments().get(rec["slug"], {}) or {}).get("one_line", "").strip()
    if judgment:
        lead += [f"**The judgment** — {judgment}", ""]
    # The DERIVED metadata box orients the reader before the prose (R5). Every field is a build-time join
    # over a census the catalogue already holds true, so the box cannot drift from the catalogue it summarizes.
    lead += _note_metadata_box_md(rec) + [""]
    if spread >= 2 and fill.get("structure"):          # figure ⟺ spread:2 (measured: 1pp+figure overflows)
        lead += [f"*The Structure of {safe} — its shape at a glance:*", "", fill["structure"], ""]
    # A lightweight pointer to the mechanism's full Gang-of-Four entry in the catalogue (this appendix is
    # interpretive and selective; the catalogue carries the exhaustive detail — R1). Replaces the old
    # "Projected from…" provenance line.
    lead += [f'*Full description → [{rec["name"]}]({rec["catalogue_html"]}).*', ""]
    return "\n".join(lead) + "\n" + body


def _humanize_slug(slug: str) -> str:
    """A slug → a Title-ish display string (`a11y-prefix` → `A11y Prefix`) — the last-resort label when a
    part slug resolves to no catalogue name."""
    return " ".join(w.capitalize() for w in slug.replace("_", "-").split("-"))


@functools.lru_cache(maxsize=1)
def _slug_name_map() -> dict[str, str]:
    """{entry-slug: catalogue name} across all 83 entries — the source for a legend/brick label. Cached (the
    entry files do not change within one build)."""
    return {e["slug"]: e["name"] for e in _appendix_entries()}


@functools.lru_cache(maxsize=1)
def _load_flagship_stack_parts() -> dict[str, list[dict]]:
    """`{stack-stem: ordered parts[]}` from the flagship-stack model, keyed by each record's `page_source`
    stem (the `_STACKS` stem the stack pages render under). Empty dict when the model is absent (the legend
    then renders nothing — a soft degrade, never a build failure)."""
    if not _FLAGSHIP_STACK_PATH.is_file():
        return {}
    data = json.loads(_FLAGSHIP_STACK_PATH.read_text(encoding="utf-8"))
    out: dict[str, list[dict]] = {}
    for rec in data.get("stacks", []):
        stem = pathlib.Path(rec.get("page_source", "")).stem
        if stem:
            out[stem] = rec.get("parts", [])
    return out


def _split_part_role(role: str) -> tuple[str, str]:
    """A model part's `role` string (`"MARK — name every insertion…"`) → (role-label, description). The label
    is the token before the em-dash (`MARK`); the description is the sentence after it. A role with no
    em-dash falls back to (first word, whole string)."""
    if "—" in role:
        label, _, rest = role.partition("—")
        return label.strip(), rest.strip()
    label = role.strip().split(" ", 1)[0] if role.strip() else ""
    return label, role.strip()


def _stack_legend_rows(stem: str, letter: str, idx: int) -> list[tuple[str, str, str, str]]:
    """The legend rows for stack `stem` at appendix locator `<letter>.<idx>` — one per constituent part in
    model order: `(role-label, mechanism-name, locator, anchor-id)`. The locator is `<letter>.<idx>.<n>`
    (e.g. `A.1.2`); the anchor is `a-<idx>-<slug>`, the id the part's inline subsection carries on the same
    page. Both the legend and the subsection anchors derive from the one ordered `parts[]`, so they cannot
    drift (the single-source discipline the stack-membership index uses)."""
    names = _slug_name_map()
    rows: list[tuple[str, str, str, str]] = []
    for n, part in enumerate(_load_flagship_stack_parts().get(stem, []), start=1):
        slug = part["slug"]
        label, _desc = _split_part_role(part.get("role", ""))
        name = names.get(slug) or _humanize_slug(slug)
        rows.append((label, name, f"{letter}.{idx}.{n}", f"a-{idx}-{slug}"))
    return rows


def _stack_legend_html(stem: str, letter: str, idx: int) -> str:
    """The build-generated linked legend rendered beneath a stack's overview figure (§13.5). Each row is the
    role label plus a link whose TEXT is the mechanism name and its generated locator — `Mutator Stamps
    (§A.1.2)` — pointing at the part's inline subsection anchor on the same page. Name + locator, never colour
    or the role abbreviation alone. The overview SVG's own internals are untouched; this legend is the
    clickable index beside it."""
    rows = _stack_legend_rows(stem, letter, idx)
    if not rows:
        return ""
    items = []
    for label, name, loc, anchor in rows:
        role_html = f'<span class="legend-role">{html.escape(label)}</span> ' if label else ""
        link = (f'<a href="#{html.escape(anchor, quote=True)}">'
                f'{inline(name)} <span class="legend-loc">(§{html.escape(loc)})</span></a>')
        items.append(f"<li>{role_html}{link}</li>")
    return ('<nav class="stack-legend" aria-label="Constituent parts of this stack, each linked to its '
            'section on this page"><ol>' + "".join(items) + "</ol></nav>")


def _stack_constituent_stub_md(stem: str, letter: str, idx: int) -> str:
    """The anchored inline-part subsections the legend links INTO — one `###` subsection per constituent, each
    carrying the `{#a-<idx>-<slug>}` anchor and a stub treatment (the model's role sentence + a pointer to the
    deeper Appendix-B note). This sub-wave emits the STRUCTURE (headings + anchors + locators) so the legend
    resolves; the 150–250-word role/receives/emits/→B treatment (§13.2) is authored in a later sub-wave. A
    stack absent from the model yields no section (the legend is likewise empty)."""
    parts = _load_flagship_stack_parts().get(stem, [])
    if not parts:
        return ""
    names = _slug_name_map()
    out = [f"## The constituent parts, in depth {{#a-{idx}-parts}}", ""]
    for n, part in enumerate(parts, start=1):
        slug = part["slug"]
        label, desc = _split_part_role(part.get("role", ""))
        name = names.get(slug) or _humanize_slug(slug)
        head = f"### {label} — {name}" if label else f"### {name}"
        out += [
            f"{head} {{#a-{idx}-{slug}}}",
            "",
            f"*{letter}.{idx}.{n} · role in the stack.* {desc}",
            "",
            "*The full constituent treatment — the role it plays, what it receives, what it emits or "
            "guarantees, and a pointer into its deeper Appendix B note — is authored in a later assembly "
            "sub-wave.*",
            "",
        ]
    return "\n".join(out).strip()


def _inject_stack_legend(body_md: str, stem: str, letter: str, idx: int) -> str:
    """Splice the linked legend directive in immediately AFTER the stack's overview-figure directive (the
    `<!-- figure: assets/<stem>.svg … -->` line in the `## Composition` section). The legend sits under the
    figure (§2.1 shape: figure → legend → parts) and links to the `{#a-<idx>-<slug>}` anchors the stack file's
    own constituent subsections carry. If the overview figure line is not found, the legend is appended so it
    still renders.

    When the stack file has NOT yet been restructured to carry authored constituent subsections (no
    `{#a-<idx>-` anchor present), fall back to appending the build-generated stub subsections so the legend
    links still resolve — the sub-wave-2 scaffold. Once a stack file authors its own anchored subsections (the
    assembled compositional form), those stubs are suppressed to avoid duplicate anchors."""
    directive = f"<!-- stack-legend: {stem} | {letter} | {idx} -->"
    lines = body_md.splitlines()
    fig_i = next((i for i, ln in enumerate(lines)
                  if ln.strip().startswith("<!-- figure:") and f"assets/{stem}.svg" in ln), None)
    if fig_i is not None:
        lines[fig_i + 1:fig_i + 1] = ["", directive]
        body_md = "\n".join(lines)
    else:
        body_md = body_md.rstrip() + "\n\n" + directive
    if f"{{#a-{idx}-" in body_md:      # authored subsections present — the stack file owns the anchors
        return body_md.rstrip()
    stubs = _stack_constituent_stub_md(stem, letter, idx)
    return body_md.rstrip() + ("\n\n" + stubs if stubs else "")


# ── Appendix C — the constraint-driven brick packer (§14) ────────────────────────────────────────────
# A build-time shelf/row packer over variable-width bricks. Each brick declares a `span` (1-col / 2-col /
# full) and optional `pair_with` / `near` adjacency hints (the declared-constraint model below). The packer
# arranges the bricks per section into rows — 1-col, 2-col, or mixed as the pack resolves — deterministically
# (catalogue order + the hints; no Date/random), whitespace-minimising against a fixed column count.

@functools.lru_cache(maxsize=1)
def _load_brick_layout() -> dict[str, dict]:
    """`{slug: {span, pair_with, near}}` — the declared brick-layout constraints (§14). Absent file → `{}`
    (every brick then defaults to a 1-col span and the packer lays a uniform grid). The spans + adjacency
    hints are SEEDED minimally now and tuned in the C assembly sub-wave, after the real grid is rendered and
    each diagram's legibility at print size is assessed (the fallback-first, refine-after discipline)."""
    if not _BRICK_LAYOUT_PATH.is_file():
        return {}
    data = json.loads(_BRICK_LAYOUT_PATH.read_text(encoding="utf-8"))
    return data.get("bricks", {})


@functools.lru_cache(maxsize=1)
def _load_brick_fitness() -> dict[str, dict]:
    """`{slug: {verdict, glyph_class?}}` — the declared visual-fitness verdicts (`book-models/brick-fitness.json`,
    §13.4 / sub-wave 5). `verdict` is PASS / SIMPLIFY (both thumbnail the entry's Structure diagram) or GLYPH
    (show the class glyph named by `glyph_class`). Absent file → `{}` (every brick then falls back to its
    diagram, or the placeholder if it has none). This is the SOLE source of the GLYPH set — the builder holds
    no hardcoded slug list."""
    if not _BRICK_FITNESS_PATH.is_file():
        return {}
    data = json.loads(_BRICK_FITNESS_PATH.read_text(encoding="utf-8"))
    return data.get("verdicts", {})


@functools.lru_cache(maxsize=1)
def _load_brick_summaries() -> dict[str, str]:
    """`{slug: curated-summary}` — the curated ≤3-sentence brick summaries (`book-models/brick-summaries.json`,
    restructure sub-wave 5b). An OVERRIDE over the `**Intent**` fallback: a slug present here renders its curated
    summary in the Appendix-C brick; every other entry keeps its Intent line. Absent file → `{}` (every brick
    then falls back to Intent). Not every entry needs one — the curated set covers the bricks whose Intent ran
    long enough to tower over its grid neighbours."""
    if not _BRICK_SUMMARIES_PATH.is_file():
        return {}
    data = json.loads(_BRICK_SUMMARIES_PATH.read_text(encoding="utf-8"))
    return data.get("summaries", {})


@functools.lru_cache(maxsize=1)
def _load_brick_applicability() -> dict[str, str]:
    """`{slug: "essential"|"specialized"}` — the curated R3 adoption signal (`book-models/brick-applicability.json`).
    Rendered as the fourth brick chip (Applicability). Absent file → `{}` (the chip then omits). NOT a quality
    ranking: `essential` = expected in nearly every governed environment; `specialized` = domain-triggered."""
    if not _BRICK_APPLICABILITY_PATH.is_file():
        return {}
    data = json.loads(_BRICK_APPLICABILITY_PATH.read_text(encoding="utf-8"))
    return {slug: (rec or {}).get("applicability", "") for slug, rec in data.get("applicability", {}).items()}


@functools.lru_cache(maxsize=1)
def _load_primary_concern() -> dict[str, str]:
    """`{slug: concern}` — the curated R4 cross-cutting organizer (`book-models/brick-metadata.json`), rendered
    as the second brick chip (Primary-concern). Each concern cross-walks 1:1 to a GEE capability. Absent → `{}`."""
    if not _BRICK_METADATA_PATH.is_file():
        return {}
    return json.loads(_BRICK_METADATA_PATH.read_text(encoding="utf-8")).get("primary_concern", {})


@functools.lru_cache(maxsize=1)
def _load_domain_specific() -> frozenset[str]:
    """The ~10 document-accessibility instance slugs (`book-models/brick-metadata.json`'s `domain_specific`).
    An entry here is one whose transferable unit is the TECHNIQUE it instantiates, not the mechanism itself —
    so its instance backref is styled LOUDER (`A document-accessibility instance of the technique: …`)."""
    if not _BRICK_METADATA_PATH.is_file():
        return frozenset()
    return frozenset(json.loads(_BRICK_METADATA_PATH.read_text(encoding="utf-8")).get("domain_specific", []))


@functools.lru_cache(maxsize=1)
def _entry_records_sorted() -> tuple[dict, ...]:
    """Every catalogue entry record in the census hierarchy — role order (`_APPENDIX_ROLES`), then family census
    number, then family, then slug — the SAME order `_build_appendix_chapters_v2` walks to number the flagships.
    Cached so the technique spine, the flagship-number map, and the census-order index share one read."""
    entries = _appendix_entries()
    role_index = {group: i for i, (_r, group) in enumerate(_APPENDIX_ROLES)}
    family_order = _family_order_from_index()
    return tuple(sorted(
        entries,
        key=lambda e: (role_index.get(e["group"], 99), family_order.get(e["family"], 999), e["family"], e["slug"])))


@functools.lru_cache(maxsize=1)
def _census_order() -> dict[str, int]:
    """`{slug: rank}` in the census hierarchy — used to order a technique's `advanced_examples` list stably."""
    return {e["slug"]: i for i, e in enumerate(_entry_records_sorted())}


@functools.lru_cache(maxsize=1)
def _entry_display_map() -> dict[str, tuple[str, str]]:
    """`{slug: (display-name, catalogue-html-link)}` for every entry — resolves a technique's `advanced_examples`
    slugs and an instance's `parent_technique` slug to their brick name + link, across zones."""
    return {e["slug"]: (e["name"], e["catalogue_html"]) for e in _appendix_entries()}


@functools.lru_cache(maxsize=1)
def _flagship_appendix_num() -> dict[str, int]:
    """`{flagship-slug: N}` — each flagship's monotonic Appendix-B rank (B.1 … B.29) in census order, computed
    exactly as `_build_appendix_chapters_v2` numbers them (which mutates its own record copies). This is the
    DERIVED source the brick C→B ref reads, so `Engineering Note → B.N` cannot drift from the note's own number."""
    flag = _flagship_slugs()
    out: dict[str, int] = {}
    n = 0
    for e in _entry_records_sorted():
        if e["slug"] in flag:
            n += 1
            out[e["slug"]] = n
    return out


@functools.lru_cache(maxsize=1)
def _technique_spine() -> dict:
    """The DERIVED technique/instance overlay (R6-safe navigational layer), read entirely from the classification
    model's dispositions — no new data. The `keep-as-L2` / `demote-to-L3` axis IS the technique/instance axis:

      * `keep-as-L2 <AbstractName>`  → a **technique** whose display name is `<AbstractName>`.
      * `demote-to-L3-under <T>` / `merge-into <T>` / `move-to-book-case <T>` → an **instance** that folds under
        technique `<T>` (resolved to its canonical brick slug; a `move-to-book-case` technique has no brick, so
        the parent slug is None and the backref names it as text).
      * `lift-to-L1 …` → a **principle** (the one placement-principle outlier), neither technique nor instance.

    Returns `{kind, abstract, parent_slug, parent_name, examples}` — `examples[technique_slug]` inverts the
    parent edges to that technique's `advanced_examples`, ordered by census rank."""
    cls = _load_classification()
    canon = {rec["parent"]: slug for slug, rec in cls.items() if rec["head"] == "keep-as-L2"}
    kind: dict[str, str] = {}
    abstract: dict[str, str] = {}
    parent_slug: dict[str, str | None] = {}
    parent_name: dict[str, str] = {}
    examples: dict[str, list[str]] = {}
    for slug, rec in cls.items():
        head, name = rec["head"], rec["parent"]
        if head == "keep-as-L2":
            kind[slug] = "technique"
            abstract[slug] = name
            examples.setdefault(slug, [])
        elif head in ("demote-to-L3-under", "merge-into", "move-to-book-case"):
            kind[slug] = "instance"
            parent_name[slug] = name
            psl = canon.get(name)               # None for the book-case technique (no in-catalogue brick)
            parent_slug[slug] = psl
            if psl is not None:
                examples.setdefault(psl, []).append(slug)
        elif head == "lift-to-L1":
            kind[slug] = "principle"
        else:
            kind[slug] = "instance"             # defensive — an unknown head is treated as a leaf
    order = _census_order()
    for k in examples:
        examples[k].sort(key=lambda s: order.get(s, 999))
    return {"kind": kind, "abstract": abstract, "parent_slug": parent_slug,
            "parent_name": parent_name, "examples": examples}


# The hard word cap on the summary a brick emits (restructure sub-wave 5b). A grid brick that towers over its
# row-neighbour with a 12–15-line summary leaves a jagged row and wasted vertical space; capping the emitted
# text keeps row heights even. The curated summaries all sit well under it; a still-long Intent fallback is
# truncated at the cap (the audit-only summary sensor flags it so a curated summary can replace it later).
_BRICK_SUMMARY_WORD_CAP = 55


def _cap_brick_summary(text: str) -> str:
    """Cap a brick summary at `_BRICK_SUMMARY_WORD_CAP` words. Under the cap the text is returned unchanged;
    over it, the summary is truncated at the word boundary and an ellipsis appended — a layout backstop for a
    long Intent fallback, never expected to fire on a curated summary."""
    words = text.split()
    if len(words) <= _BRICK_SUMMARY_WORD_CAP:
        return text
    return " ".join(words[:_BRICK_SUMMARY_WORD_CAP]).rstrip(",;:.") + "…"


def _structure_mermaid_source(fill: dict) -> str | None:
    """The ```mermaid fence body from an entry's Structure fill slot, or None if the entry carries no diagram
    (the root `agent/ models-bridge/ product/` framing entries have no fill). The Structure slot is prose plus
    one mermaid fence plus an accessible-description line; we lift just the fence body for thumbnail rendering."""
    struct = (fill or {}).get("structure")
    if not struct:
        return None
    m = re.search(r"```mermaid\s*\n(.*?)\n```", struct, re.S)
    return m.group(1).strip() if m else None


def _brick_thumb_svg_path(cell: dict) -> pathlib.Path | None:
    """The on-disk SVG for a brick's thumbnail — a class glyph for a GLYPH verdict, else the entry's Structure
    diagram rendered to a cached SVG (fails loud if mmdc is missing, like every other diagram). Returns None
    when the entry has no diagram and no GLYPH assignment, so the caller keeps the text placeholder. One path
    serves both projections: the HTML build inlines it, the Typst build `#image`s it, so they cannot diverge."""
    verdict = cell.get("verdict")
    if verdict == "GLYPH":
        gclass = cell.get("glyph_class")
        if gclass:
            p = _GLYPH_ASSET_DIR / f"glyph-{gclass}.svg"
            if p.is_file():
                return p
    src = cell.get("structure_mermaid")
    if not src:
        return None
    render_mermaid_svg(src)                       # render + cache (fails loud if mmdc absent)
    p = _MERMAID_CACHE / f"{_mermaid_cache_key(src)}.svg"
    return p if p.is_file() else None


def _inline_svg_for_thumb(path: pathlib.Path, uid: str) -> str:
    """Splice an on-disk SVG file down to its `<svg>…</svg>`, stripping the XML prolog / doctype and the fixed
    width/height (so the `.brick-fig svg` CSS max-width/height rule governs sizing) — the same reduction
    `render_mermaid_svg` applies to inline mermaid SVGs, reused here for both glyph assets and the mermaid
    cache files a brick thumbnail draws.

    Every `id` (and its `#id` / `aria-labelledby` references) is suffixed with `uid` (the brick slug) so a
    class glyph reused across bricks — `graph` covers three GLYPH entries — never emits a duplicate ID on the
    one catalogue page, and a mermaid diagram's arrowhead `url(#…)` refs stay internally consistent."""
    svg = path.read_text(encoding="utf-8")
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg, flags=re.I)
    m = re.search(r"<svg\b.*</svg>", svg, re.S)
    if m:
        svg = m.group(0)
    svg = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
    svg = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
    suffix = "-" + re.sub(r"[^a-zA-Z0-9_-]", "", uid)
    ids = sorted(set(re.findall(r'\bid="([^"]+)"', svg)), key=len, reverse=True)
    for old in ids:
        new = old + suffix
        svg = svg.replace(f'id="{old}"', f'id="{new}"')
        svg = svg.replace(f"#{old}", f"#{new}")           # url(#id) + href="#id"
    svg = re.sub(
        r'aria-labelledby="([^"]+)"',
        lambda mm: 'aria-labelledby="' + " ".join(t + suffix for t in mm.group(1).split()) + '"',
        svg,
    )
    return svg


def _brick_span(slug: str, ncols: int) -> int:
    """The column span for a brick: the declared `span` (`1`/`2`/`"full"`), clamped to `[1, ncols]`. A wide
    diagram declares `2` or `full`; the default is a 1-col brick. `full` maps to the whole row."""
    raw = _load_brick_layout().get(slug, {}).get("span", 1)
    if isinstance(raw, str) and raw.strip().lower() == "full":
        return ncols
    try:
        n = int(raw)
    except (TypeError, ValueError):
        n = 1
    return max(1, min(n, ncols))


def _brick_order(bricks: list[dict]) -> list[dict]:
    """Reorder bricks so declared adjacency hints are honoured before packing: after each brick, pull in its
    `pair_with` sibling (place side by side) then its `near` sibling (keep sequentially close), if present in
    the same section and not already placed. Deterministic — a stable walk of the catalogue order with the
    hint pulls applied in a fixed (`pair_with` then `near`) order."""
    layout = _load_brick_layout()
    by_slug = {b["slug"]: b for b in bricks}
    placed: list[dict] = []
    used: set[str] = set()
    for b in bricks:
        if b["slug"] in used:
            continue
        placed.append(b)
        used.add(b["slug"])
        for hint in ("pair_with", "near"):
            tgt = layout.get(b["slug"], {}).get(hint)
            if tgt and tgt in by_slug and tgt not in used:
                placed.append(by_slug[tgt])
                used.add(tgt)
    return placed


def _brick_pack(bricks: list[dict], ncols: int = 2) -> list[list[dict]]:
    """Shelf/row-pack the bricks into rows that each sum to ≤ `ncols` columns (§14). Walks the
    adjacency-ordered bricks; a brick whose span would overflow the current row starts a new row; a full-width
    brick takes its own row. Deterministic: the same bricks + layout yield the same grid every build."""
    rows: list[list[dict]] = []
    row: list[dict] = []
    used = 0
    for b in _brick_order(bricks):
        span = b["span"]
        if used + span > ncols and row:
            rows.append(row)
            row, used = [], 0
        row.append(b)
        used += span
        if used >= ncols:
            rows.append(row)
            row, used = [], 0
    if row:
        rows.append(row)
    return rows


def _brick_cells(group: str, flagship: set[str], ncols: int) -> list[dict]:
    """The ordered brick-cell records for one role zone — every catalogue entry in `group`, in the census
    hierarchy (family census number, then within-family slug), each carrying the fields the cell template
    renders: name, catalogue link, family, enforcement, computed span, flagship flag, and the summary — the
    curated brick summary (`book-models/brick-summaries.json`) when the slug carries one, else the entry's
    Intent fallback — capped at `_BRICK_SUMMARY_WORD_CAP` words so a long summary can't tower over its row."""
    family_order = _family_order_from_index()
    entries = [e for e in _appendix_entries() if e["group"] == group]
    entries.sort(key=lambda e: (family_order.get(e["family"], 999), e["family"], e["slug"]))
    fitness = _load_brick_fitness()
    curated = _load_brick_summaries()
    concern = _load_primary_concern()
    applic = _load_brick_applicability()
    enf_combined = _note_enforcement_map()       # Hard | Soft | Soft·Hard, from the INDEX Enf. column
    spine = _technique_spine()
    domain_specific = _load_domain_specific()
    fnum = _flagship_appendix_num()
    disp_name = _entry_display_map()
    cells: list[dict] = []
    for e in entries:
        slug = e["slug"]
        intent = (e.get("intent") or "").strip()
        fit = fitness.get(slug, {})
        summary = _cap_brick_summary((curated.get(slug) or intent).strip())
        kind = spine["kind"].get(slug)
        # Resolve the technique's advanced-example slugs and an instance's parent slug to (name, link) pairs.
        adv = [(disp_name[s][0], disp_name[s][1]) for s in spine["examples"].get(slug, []) if s in disp_name]
        parent_slug = spine["parent_slug"].get(slug)
        parent_link = disp_name[parent_slug][1] if parent_slug in disp_name else None
        cells.append({
            "slug": slug,
            "name": e["name"],
            "catalogue_html": e["catalogue_html"],
            "group": e["group"],
            "family": e["family"],
            "enforcement": e.get("enforcement"),
            "enforcement_combined": enf_combined.get(slug) or (e.get("enforcement") or "").capitalize(),
            "primary_concern": concern.get(slug),
            "applicability": applic.get(slug),
            "span": _brick_span(slug, ncols),
            "is_flagship": slug in flagship,
            "appendix_num": fnum.get(slug),               # B.N rank on a flagship, else None
            "kind": kind,                                  # technique | instance | principle | None
            "abstract_name": spine["abstract"].get(slug),  # technique display name (kicker)
            "parent_technique_name": spine["parent_name"].get(slug),  # instance backref target name
            "parent_technique_link": parent_link,          # instance backref target link (None → text only)
            "advanced_examples": adv,                      # [(name, link), …] for a technique
            "is_domain_specific": slug in domain_specific,  # louder instance backref for the ~10 doc-a11y instances
            "summary": summary,
            "verdict": fit.get("verdict"),               # PASS | SIMPLIFY | GLYPH | None
            "glyph_class": fit.get("glyph_class"),        # set only on GLYPH verdicts
            "structure_mermaid": _structure_mermaid_source(e.get("fill") or {}),
        })
    return cells


def _brick_meta_line(cell: dict) -> str:
    """The four-facet brick chip line: `Family · Primary-concern · Enforcement · Applicability`. Role/zone is
    NOT a chip — the C.1/C.2/C.3 section the brick sits in already carries it, so the freed slot spends on
    concern + applicability the reader can't otherwise see. Enforcement carries the combined `Soft·Hard` for the
    dual entries (a soft aim shipped with a hard sensor). A missing curated facet degrades to `—`."""
    fam = _humanize_slug(cell["family"])
    concern = cell.get("primary_concern") or "—"
    enf = cell.get("enforcement_combined") or "—"
    applic = (cell.get("applicability") or "").capitalize() or "—"
    return f"{fam} · {concern} · {enf} · {applic}"


_BRICK_NCOLS = 2  # §13.4 / §"Recommended final architecture": TWO print columns (three forces diagrams too small).


def _brick_grid_html(group: str) -> str:
    """The packed brick grid for one Appendix-C role zone (§14). A CSS grid whose columns each brick spans by
    its computed width; every cell is a bordered card — a figure thumbnail slot, the mechanism name (linked to
    its full catalogue entry online), a stub three-sentence summary, and the metadata footer. Thumbnails are
    UNNUMBERED by construction (§5.4): bare cells, no `<figure>`/caption, so 83 thumbnails never enter the
    figure-numbering stream. Responsive + theme-aware via the design tokens the page template imports."""
    flagship = _flagship_slugs()
    cells = _brick_cells(group, flagship, _BRICK_NCOLS)
    if not cells:
        return ""
    rendered: list[str] = []
    for row in _brick_pack(cells, _BRICK_NCOLS):
        for c in row:
            span = c["span"]
            online = " (online)" if not c["is_flagship"] else ""
            summary = inline(c["summary"]) if c["summary"] else \
                "<em>Three-sentence summary authored in a later sub-wave.</em>"
            thumb_path = _brick_thumb_svg_path(c)
            glyph_cls = " brick-fig-glyph" if c.get("verdict") == "GLYPH" else ""
            fig = (f'<div class="brick-fig{glyph_cls}" aria-hidden="true">'
                   f'{_inline_svg_for_thumb(thumb_path, c["slug"])}</div>'
                   if thumb_path else
                   '<div class="brick-fig" aria-hidden="true"><span>Structure diagram</span></div>')

            # ── The thin technique/instance overlay (R6-safe: text lines, never a size change) ──
            # TECHNIQUE brick → an `abstract_name` kicker over the title; INSTANCE brick → a backref to the
            # technique it folds under, styled LOUDER for the ~10 document-accessibility instances.
            kicker = (f'<p class="brick-kicker">Technique · {inline(c["abstract_name"])}</p>'
                      if c.get("kind") == "technique" and c.get("abstract_name") else "")
            backref = ""
            if c.get("kind") == "instance" and c.get("parent_technique_name"):
                pname = inline(c["parent_technique_name"])
                target = (f'<a href="{html.escape(c["parent_technique_link"], quote=True)}">{pname}</a>'
                          if c.get("parent_technique_link") else pname)
                if c.get("is_domain_specific"):
                    backref = (f'<p class="brick-instance brick-instance-domain">A document-accessibility '
                               f'instance of the technique: {target} &rarr;</p>')
                else:
                    backref = f'<p class="brick-instance">An instance of: {target} &rarr;</p>'
            # TECHNIQUE with in-catalogue instances → a quiet "Advanced examples →" line.
            adv = ""
            if c.get("kind") == "technique" and c.get("advanced_examples"):
                links = ", ".join(
                    f'<a href="{html.escape(url, quote=True)}">{inline(nm)}</a>'
                    for nm, url in c["advanced_examples"])
                adv = f'<p class="brick-adv">Advanced examples &rarr; {links}</p>'
            # C→B (R2): a flagship carries a lightweight Engineering-Note ref to its Appendix-B deep dive.
            note_ref = ""
            if c.get("is_flagship") and c.get("appendix_num"):
                note_ref = (f'<p class="brick-note-ref">Engineering Note &rarr; '
                            f'<a href="appendix-b-{html.escape(c["slug"], quote=True)}.html">'
                            f'B.{c["appendix_num"]}</a></p>')

            rendered.append(
                f'<div class="brick" style="grid-column: span {span};">'
                f'{fig}'
                f'{kicker}'
                f'<p class="brick-name"><a href="{html.escape(c["catalogue_html"], quote=True)}">'
                f'{inline(c["name"])}</a>{online}</p>'
                f'{backref}'
                f'<p class="brick-sum">{summary}</p>'
                f'{adv}'
                f'<p class="brick-meta">{html.escape(_brick_meta_line(c))}</p>'
                f'{note_ref}'
                "</div>"
            )
    return (f'<div class="brick-grid" style="--brick-cols: {_BRICK_NCOLS};">'
            + "".join(rendered) + "</div>")


# The publication selection is distinct from the retained catalogue/research
# appendices above. All formats and native-source discovery use this one roster.
_PUBLISHED_APPENDICES = (
    {
        "letter": "A", "title": "MAGE Engineering Blueprints",
        "slug": "appendix-handbook", "directory": "appendix-handbook",
        "pages": (
            ("engineering-moves", "Reading and Adapting the Blueprints"),
            ("model-driven-deployment", "Blueprint: Model-Driven Deployment"),
            ("controlled-mutation", "Blueprint: Controlled Mutation"),
            ("substitutable-reasoning", "Blueprint: Substitutable Reasoning"),
            ("governed-delegation", "Blueprint: Governed Delegation"),
            ("model-based-test-selection", "Blueprint: Model-Based Regression-Test Selection"),
            ("remediation-computation-graph", "Blueprint: Remediation-Computation Graph"),
            ("job-ownership-and-recovery", "Blueprint: Job Ownership and Recovery"),
            ("resource-models-and-execution-design", "Blueprint: Resource Models and Execution Design"),
            ("maintaining-the-machinery", "Maintaining the Machinery"),
            ("designing-your-own-blueprint", "Designing Your Own Blueprint"),
        ),
    },
    {
        "letter": "B", "title": "Practicing MAGE",
        "slug": "appendix-practicing-mage", "directory": "appendix-practicing-mage",
        "pages": (
            ("getting-started", "Getting Started"),
            ("brownfield-migration", "Brownfield Migration"),
            ("operating-a-gee", "Operating a GEE"),
            ("measuring-mage", "Measuring MAGE"),
        ),
    },
    {
        "letter": "C", "title": "Teaching with MAGE",
        "slug": "appendix-teaching-mage", "directory": "appendix-teaching-mage",
        "pages": (
            ("teaching-engineering", "Teaching Engineering in the Age of Delegation"),
            ("organizing-a-course", "Organizing a Course Around MAGE"),
            ("regulation-grounded-projects", "Project-Based Learning Grounded in Regulation"),
            ("assessing-competence", "Assessing Engineering Competence"),
            ("teaching-materials", "Accompanying Teaching Materials"),
        ),
    },
)


def _build_appendix_chapters_v2(next_part: int, for_print: bool = False) -> list[dict]:
    """Build the selected hand-authored appendices, identically for web/PDF.

    Missing selected content is an error: silently filtering a section would change
    numbering and could falsely make a broken publication selection look complete.
    The catalogue census is deliberately not a prerequisite for this authored book.
    """
    chapters: list[dict] = []
    for offset, spec in enumerate(_PUBLISHED_APPENDICES):
        directory = HERE / spec["directory"]
        stems = ("_opening", *(stem for stem, _title in spec["pages"]))
        missing = [directory / f"{stem}.md" for stem in stems
                   if not (directory / f"{stem}.md").is_file()]
        if missing:
            raise SystemExit("published appendix source missing: " + ", ".join(map(str, missing)))
        chapters += build_hand_authored_appendix(
            next_part + offset, letter=spec["letter"], part_name=spec["title"],
            opening_slug=spec["slug"],
            opening_prose=_load_opening(directory / "_opening.md"),
            content_dir=directory, pages_source=spec["pages"],
            locator_figs=True, locator_heading=True)
    return chapters


def _role_dir_slug(group: str) -> str:
    return group.lower().replace(" ", "-")


_FIGURE_HREF_RE = re.compile(r'href="((?:agent|models-bridge|product)/[^"/]+/([^"/]+)\.html)"')
# Root-relative sibling pages the figure links to (census, codegen'd views, quick-start, dev-workflow) —
# these sit one dir up from book/, so re-point them with a `../` prefix in the book copy.
_FIGURE_ROOT_LINK_RE = re.compile(
    r'href="((?:index|catalogue-views|quick-start|development-workflow|ABSTRACTIONS|README)\.html)"')


def _emit_rewired_figure(anchor_map: dict[str, str]) -> None:
    """Copy the catalogue's clickable mechanism-map figure into `book/`, rewiring every mechanism chip so
    it links to that mechanism as rendered IN THIS APPENDIX (`appendix-<letter>-<role>.html#<slug>`) rather
    than to the live catalogue entry page. The figure is self-contained (inline SVG + inline styles, no
    script or CDN), so the copy stands alone at book depth; catalogue-root links (the census, the codegen'd
    views) are re-pointed one level up. Skips silently if the source figure is absent."""
    src = ROOT / "catalogue-figure.html"
    if not src.is_file():
        return
    doc = src.read_text(encoding="utf-8")

    def _mech(m: "re.Match[str]") -> str:
        slug = m.group(2)
        target = anchor_map.get(slug)
        # An unmapped mechanism (should not happen — every chip is a catalogue entry) keeps its original
        # link, re-pointed to the catalogue root so it still resolves from book depth.
        return f'href="{target}"' if target else f'href="../{m.group(1)}"'

    doc = _FIGURE_HREF_RE.sub(_mech, doc)
    # Catalogue-root pages (census, codegen'd views, dev-workflow) sit one dir up from book/.
    doc = _FIGURE_ROOT_LINK_RE.sub(lambda m: f'href="../{m.group(1)}"', doc)
    # Note in the served copy that it is generated/rewired (the source is hand-authored at the root).
    doc = doc.replace(
        "<head>",
        "<head>\n<!-- REWIRED COPY (generated by build_book.py): chips link into the book appendix. "
        "Edit the source at the catalogue root, not this copy. -->",
        1,
    )
    (HERE / _BOOK_FIGURE_NAME).write_text(doc, encoding="utf-8")


def _appendix_anchor_map(entries: list[dict]) -> dict[str, str]:
    """Map each catalogue entry slug → the URL the mechanism-map figure's chip should point at, following the
    print/web split. A FLAGSHIP entry (carrying `page_slug`, set by build_appendix_chapters) points at its
    in-book pattern page (`appendix-<letter>-<slug>.html`); a NON-FLAGSHIP entry points at its live WEB
    catalogue page (`../<role>/<family>/<slug>.html`, its `catalogue_html`). So the clickable map sends
    flagship chips into the print appendix and the rest to the web — nothing dangles."""
    return {e["slug"]: (f"{e['page_slug']}.html" if "page_slug" in e else e["catalogue_html"])
            for e in entries}


# ─────────────────────────── Curated concept index — index-def / index-example tags ───────────────────────────
# Two HTML-comment tags (book/BUILD.md §6) let an author point the index at a concept's DEFINING
# paragraph and its EXAMPLE paragraphs, instead of a heading-heuristic occurrence scan. The harvest below
# walks every page in reading order, assigns each example a global anchor number, and validates the tags
# (a concept has one canonical definition; a slug must be registered; an example needs a definition).

_CONCEPT_RE = re.compile(r"-\s*concept:\s*([a-z0-9-]+)\s*\|\s*(.+?)\s*$")
#: The two-tier term registry line: `- term: <slug> | <tier>`, tier ∈ {section, local}. The tier annotation
#: that the drain's `terms:` / `section-terms:` tagging resolves against (index-terms.md §"Term tiers").
_TERM_TIER_RE = re.compile(r"-\s*term:\s*([a-z0-9-]+)\s*\|\s*(section|local)\s*$")
#: The two valid term tiers — the closed set the `term-tags-registered` lint checks membership against.
TERM_TIERS = ("section", "local")


def _load_term_tiers() -> dict[str, str]:
    """Read the two-tier term registry from `index-terms.md` → {slug: tier}. Every `- concept:` slug DEFAULTS
    to `tier: section` (seeding the 135 existing concepts as section-tier); an explicit `- term: <slug> |
    <tier>` row registers a new local term OR overrides a concept slug's default tier. This is the SSOT the
    drain's `terms:`/`section-terms:` tagging resolves against — one file, no parallel registry (index-terms.md
    §"Term tiers"). A `- term:` row for an unknown tier is a build-loud error (a typo, caught before it drops
    the term silently)."""
    tiers: dict[str, str] = {slug: "section" for slug in _load_concept_registry()}  # concepts default section
    it = HERE / _INDEX_TERMS_FILE
    if it.is_file():
        for line in it.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("- term:"):
                m = _TERM_TIER_RE.match(s)
                if not m:
                    raise SystemExit(f"index-terms.md: malformed `- term:` tier row {s!r} "
                                     f"(want `- term: <slug> | section|local`)")
                tiers[m.group(1)] = m.group(2)  # explicit row registers / overrides
    return tiers


def _load_concept_registry() -> dict[str, str]:
    """Read the `- concept: <slug> | <Display Name>` lines from `index-terms.md` → {slug: display}. A tag
    whose slug is absent from this registry is a build-loud error (catches a typo before it silently drops
    the concept). The display name is authored here once, not scraped from prose."""
    reg: dict[str, str] = {}
    it = HERE / _INDEX_TERMS_FILE
    if not it.is_file():
        return reg
    for line in it.read_text(encoding="utf-8").splitlines():
        m = _CONCEPT_RE.match(line.strip())
        if m:
            slug, display = m.group(1), m.group(2).strip()
            if slug in reg:
                raise SystemExit(f"index-terms.md: duplicate concept registration for '{slug}'")
            reg[slug] = display
    return reg


def _harvest_concept_tags(chapters: list[dict]) -> tuple[dict, dict]:
    """Walk every page's `body_md` in reading order for `index-def` / `index-example` tags. Returns
    `(registry, page_anchor_maps)`:

    - `registry` — {slug: {"display", "def": (page, anchor_id) | None, "examples": [(page, anchor_id), …]}}
      keyed by concept slug, examples in global reading order (anchor `idx-ex-<slug>-<n>`, n starting at 1).
    - `page_anchor_maps` — {page_slug: {(concept, kind, occ_on_page): anchor_id}} so the renderer can attach
      the exact anchor the index links to, matching per-page tag occurrence order.

    Fails loud on: a slug not registered in `index-terms.md`; a second `index-def` for one concept; an
    `index-example` for a concept that has no `index-def` anywhere in the book."""
    registry_names = _load_concept_registry()
    reg: dict[str, dict] = {}
    page_maps: dict[str, dict[tuple[str, str, int], str]] = {}
    ex_counter: dict[str, int] = {}

    def _slot(slug: str) -> dict:
        if slug not in registry_names:
            raise SystemExit(
                f"index tag references unregistered concept '{slug}' — add "
                f"`- concept: {slug} | <Display Name>` to {_INDEX_TERMS_FILE}")
        return reg.setdefault(
            slug, {"display": registry_names[slug], "def": None, "examples": []})

    def _tag_lines(md: str):
        # Follow the renderer's blockquote recursion and skip literal code.
        # Peeling leading markers also handles a box-family tag glued to its inset.
        for block in _split_blocks(md):
            lines = block.strip("\n").splitlines()
            while lines and _MARKER_COMMENT_RE.match(lines[0].strip()):
                yield lines.pop(0)
            if not lines:
                continue
            if all(line.strip().startswith(">") for line in lines):
                yield from _tag_lines("\n".join(_strip_blockquote_prefix(line) for line in lines))
            elif not lines[0].strip().startswith("```"):
                yield from lines

    for pg in chapters:
        pslug = pg["slug"]
        pmap = page_maps.setdefault(pslug, {})
        per_page_occ: dict[tuple[str, str], int] = {}
        for line in _tag_lines(pg["body_md"]):
            s = line.strip()
            md = INDEX_DEF_RE.match(s)
            if md:
                slug = md.group(1)
                slot = _slot(slug)
                if slot["def"] is not None:
                    raise SystemExit(
                        f"duplicate index-def for concept '{slug}' — a concept has one canonical "
                        f"definition (already at {slot['def'][0]}, again on {pslug})")
                anchor = f"idx-def-{slug}"
                slot["def"] = (pg, anchor)
                occ = per_page_occ.get((slug, "def"), 0)
                pmap[(slug, "def", occ)] = anchor
                per_page_occ[(slug, "def")] = occ + 1
                continue
            me = INDEX_EXAMPLE_RE.match(s)
            if me:
                slug = me.group(1)
                _slot(slug)  # register / validate the slug
                n = ex_counter.get(slug, 0) + 1
                ex_counter[slug] = n
                anchor = f"idx-ex-{slug}-{n}"
                reg[slug]["examples"].append((pg, anchor))
                occ = per_page_occ.get((slug, "ex"), 0)
                pmap[(slug, "ex", occ)] = anchor
                per_page_occ[(slug, "ex")] = occ + 1

    # An example with no definition is a build-loud error.
    for slug, slot in reg.items():
        if slot["def"] is None and slot["examples"]:
            raise SystemExit(
                f"concept '{slug}' has index-example tag(s) but no index-def — mark its defining "
                f"paragraph with `<!-- index-def: {slug} -->`")
    return reg, page_maps


# ─────────────────────────── Book index — autogenerated term index ───────────────────────────
# Merge two term sources (the self-communicate LEXICON's house vocabulary + the book's own curated
# concepts/proper-nouns in `index-terms.md`), occurrence-scan every chapter + appendix page, keep the
# most significant sites per term (capped so the index reads curated, not a frequency dump), and emit a
# single alphabetized `book-index.html`. It is a soft, best-effort index: a term that never occurs in the
# prose is dropped, so the index only lists terms the reader can actually find.

_LEXICON_REL = ("..", "plugin", "mage", "skills", "self-communicate", "writing", "lexicon.md")
_INDEX_TERMS_FILE = "index-terms.md"
_MAX_REFS_PER_TERM = 4  # cap so the index reads curated, not a word-frequency dump
_MIN_TERM_LEN = 3       # skip 1–2 char "terms" (noise)


def _clean_term(raw: str) -> str:
    """Strip markdown/backticks and a trailing `@ch..` hint or a `(qualifier)` off a raw term string, for
    the display + match form. Keeps the term's core words."""
    t = raw.strip()
    t = re.sub(r"\s*@[\w-]+\s*$", "", t)               # drop the `@ch03` / `@context-a` chapter hint
    t = t.replace("`", "").replace("**", "").replace("*", "")
    # Drop a trailing parenthetical qualifier for the DISPLAY term (kept short); matching uses the head.
    return t.strip()


@functools.lru_cache(maxsize=1)
def _index_aliases() -> dict[str, list[str]]:
    """Authored search forms whose wording differs from the displayed index term."""
    path = HERE / _INDEX_TERMS_FILE
    if not path.is_file():
        return {}
    aliases: dict[str, list[str]] = {}
    for display, forms in re.findall(r"<!--\s*index-alias:\s*([^|]+)\|\s*(.*?)\s*-->", path.read_text(encoding="utf-8")):
        aliases.setdefault(display.strip().lower(), []).extend(
            form.strip().lower() for form in forms.split("|") if form.strip()
        )
    return aliases


def _match_keys(term: str) -> list[str]:
    """The lowercase substrings to search the prose for, for one display term. Uses the term head (before a
    parenthetical) and, when a `/` alias-run is present, each alternative — so 'runbook / playbook' matches
    either word. Short/again-noisy fragments are dropped by the caller."""
    head = re.sub(r"\s*\([^)]*\)\s*", " ", term).strip()   # 'skill (soft control)' -> 'skill'
    parts = [p.strip() for p in re.split(r"\s*/\s*", head) if p.strip()]
    keys = (parts or [head]) + _index_aliases().get(term.lower(), [])
    return [k.lower() for k in keys if len(k) >= _MIN_TERM_LEN]


def _load_index_terms() -> list[str]:
    """Read the two term sources → an ordered, de-duplicated list of display terms. Source 1: the lexicon's
    bold first-column table terms (its house vocabulary). Source 2: the book's own `index-terms.md` bullets
    (concepts + proper nouns). A term appearing in both keeps its first (cleaned) form."""
    terms: list[str] = []
    seen: set[str] = set()

    def _add(raw: str) -> None:
        t = _clean_term(raw)
        if not t:
            return
        key = t.lower()
        if key not in seen:
            seen.add(key)
            terms.append(t)

    # Source 1 — the lexicon table's bold first-column terms.
    lex = HERE.joinpath(*_LEXICON_REL)
    if lex.is_file():
        for line in lex.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\|\s*\*\*(.+?)\*\*", line)
            if m:
                # A cell may hold two forms joined by ' / ' — keep the whole cell as one display term.
                _add(m.group(1))
    # Source 2 — the book's curated concepts + proper nouns (bulleted, may carry `@ch..`).
    it = HERE / _INDEX_TERMS_FILE
    if it.is_file():
        for line in it.read_text(encoding="utf-8").splitlines():
            m = re.match(r"-\s+(.+?)\s*$", line)
            if not m:
                continue
            raw = m.group(1)
            # Skip parenthetical-only meta bullets ("(timeline … — fill from context-b once drafted)").
            if raw.startswith("("):
                continue
            # Skip `concept: <slug> | <Display>` registry lines — those drive the curated concept index,
            # not the occurrence scan (their display names enter via the curated-entry path).
            if raw.startswith("concept:"):
                continue
            _add(raw)
    return terms


class _PageScan(NamedTuple):
    """One page's precomputed scan structures for the occurrence index. `order` is the reading-order index
    (the tie-break key); `low` is the point-decorator-stripped body lowercased (the substring-occurrence
    test); `heading_lows` are the page's stripped-and-lowercased heading lines (the heading-significance
    test). `pg` is the page record itself."""
    order: int
    low: str
    heading_lows: list[str]
    pg: dict


def _build_page_scan_index(pages: list[dict]) -> list[_PageScan]:
    """Precompute, ONCE per page, the normalized structures every per-term index scan needs. The index build
    was O(terms × pages × normalize): `_scan_term_refs` re-ran `_strip_point_decorators` + `.lower()` +
    `splitlines()` on every page for each of the ~300 terms (~40k redundant re-normalizations of the same
    bodies). Hoisting the normalize here makes it O(pages × normalize + terms × pages × membership) — the
    expensive normalize runs once per page; the per-term work drops to substring membership tests. Reader-
    visible prose only: the authored `<!-- point: … -->` decorators are stripped so a term appearing solely
    inside a canonical-point never spawns a phantom occurrence reference (same rule as before, hoisted)."""
    scan: list[_PageScan] = []
    for order, pg in enumerate(pages):
        md = _strip_point_decorators(pg["body_md"])
        heading_lows: list[str] = []
        for ln in md.splitlines():
            s = ln.strip()
            if s.startswith("#"):
                heading_lows.append(s.lower())
        scan.append(_PageScan(order, md.lower(), heading_lows, pg))
    return scan


def _scan_term_refs(term: str, page_scan: list[_PageScan]) -> list[dict]:
    """Find which pages mention `term`, ranked by significance. A page where the term appears in a heading
    (`# ` / `## ` / `### `) ranks above a body-only mention; ties break on reading order. Returns up to
    `_MAX_REFS_PER_TERM` page records. `page_scan` is the once-per-page precompute from
    `_build_page_scan_index` — the normalization is hoisted there, so this is pure membership testing."""
    keys = _match_keys(term)
    if not keys:
        return []
    scored: list[tuple[int, int, dict]] = []
    for order, low, heading_lows, pg in page_scan:
        if not any(k in low for k in keys):
            continue
        # Significance: does the term appear in a heading line on this page?
        in_heading = any(k in hl for hl in heading_lows for k in keys)
        scored.append((0 if in_heading else 1, order, pg))
    scored.sort(key=lambda t: (t[0], t[1]))
    return [pg for _sig, _o, pg in scored[:_MAX_REFS_PER_TERM]]


def _index_ref_label(pg: dict) -> str:
    """The short locator shown beside an index term for one page: 'Appendix A', 'Preface', or '§N.M'."""
    if pg.get("is_appendix"):
        # Per-pattern titles read 'Appendix A - 1. Brief-linting' → locator 'Appendix A - 1'; a stack page
        # 'Appendix D - 1. The MBSE stack' → 'Appendix D - 1'. A v2 locator-heading page (App-D) reads
        # 'D.1 The Operator's Dashboard' → 'Appendix D - 1' via the second match, so its index locator stays
        # consistent with the other appendices even though its heading dropped the 'Appendix … - ' prefix. An
        # opening front-door page ('Appendix — the pattern language' / 'Appendix D — Mechanism Stacks', no
        # numbered '. ') → its 'Appendix …' prefix via the '—' split. Prefer the '<letter> - <n>.' numbered split.
        title = pg["chapter_title"]
        m = re.match(r"^(Appendix\s+[A-Z]\s+-\s+\d+)\.", title)
        if m:
            return m.group(1).strip()
        m2 = re.match(r"^([A-Z])\.(\d+)\s", title)   # v2 locator heading: "D.1 The Operator's Dashboard"
        if m2:
            return f"Appendix {m2.group(1)} - {m2.group(2)}"
        if "·" in title:
            return title.split("·")[0].strip()
        if "—" in title:
            return title.split("—")[0].strip()
        return title
    if pg.get("is_part_page"):
        return f'Chapter {pg["part"]}'
    if pg.get("is_appendix_divider"):
        return pg["chapter_title"]
    if pg.get("is_matter"):
        return pg["chapter_title"]
    if pg.get("is_coda"):
        return pg["chapter_title"]   # the unnumbered coda carries no '§N.M' locator (it has no number)
    return f'§{pg["part"]}.{pg["chapter"]}'


def _curated_concept_entries(registry: dict[str, dict]) -> list[dict]:
    """Turn the harvested concept registry into curated index entries: one per concept that carries a
    definition, with its `definition of:` locator and ordered `examples of:` locators. Each locator links
    the specific anchor (`#idx-def-<slug>` / `#idx-ex-<slug>-<n>`)."""
    entries: list[dict] = []
    for slug, slot in registry.items():
        if slot["def"] is None:
            continue  # a concept with no definition contributes no curated entry
        def_pg, def_anchor = slot["def"]
        entries.append({
            "kind": "curated",
            "term": slot["display"],
            "def": (def_pg, def_anchor),
            "examples": list(slot["examples"]),
        })
    return entries


def build_index_entries(chapters: list[dict], concept_registry: dict[str, dict] | None = None) -> list[dict]:
    """Compute the index. Two entry kinds interleave alphabetically:

    - **Curated** — a concept carrying `index-def` / `index-example` tags, rendered as a `definition of:` /
      `examples of:` shape leading with the author-named sites.
    - **Occurrence** — a term with no curated tags, rendered as the capped, ranked page list from the scan.

    A curated concept whose display name also matches a scanned term SUPPRESSES that occurrence entry (a
    concept is not listed twice). A term that never occurs is dropped (the index lists only findable terms)."""
    concept_registry = concept_registry or {}
    entries: list[dict] = []
    seen_display: set[str] = set()

    # Curated entries first — they win over a same-named occurrence entry.
    for e in _curated_concept_entries(concept_registry):
        key = e["term"].lower()
        if key in seen_display:
            continue
        seen_display.add(key)
        entries.append(e)

    # Occurrence entries for every remaining findable term. Normalize each page ONCE up front (the scan
    # index), then every term is a pure membership test against it — not a re-normalization of every body.
    page_scan = _build_page_scan_index(chapters)
    for term in _load_index_terms():
        key = term.lower()
        if key in seen_display:
            continue
        refs = _scan_term_refs(term, page_scan)
        if not refs:
            continue
        seen_display.add(key)
        entries.append({"kind": "occurrence", "term": term, "refs": refs})

    entries.sort(key=lambda e: e["term"].lower())
    return entries


def _anchored_locator(pg: dict, anchor: str) -> str:
    """One curated locator: a link to `<slug>.html#<anchor>` labelled by the short page locator."""
    return (f'<a href="{pg["slug"]}.html#{html.escape(anchor, quote=True)}">'
            f'{html.escape(_index_ref_label(pg))}</a>')


def build_index_page(chapters: list[dict], concept_registry: dict[str, dict] | None = None,
                     word_counts: "WordCounts | None" = None) -> str:
    """Render the term-index page (`book-index`) body from the computed entries — an alphabetized index
    (curated concept entries + occurrence term entries) grouped by first letter. Returns the page's
    main-content HTML (the emitter wraps it)."""
    entries = build_index_entries(chapters, concept_registry)
    groups: dict[str, list[dict]] = {}
    for e in entries:
        first = e["term"][0].upper()
        letter = first if first.isalpha() else "#"
        groups.setdefault(letter, []).append(e)

    rows: list[str] = []
    for letter in sorted(groups):
        rows.append(f'<div class="part">{html.escape(letter)}</div>')
        rows.append("<ul>")
        for e in groups[letter]:
            if e.get("kind") == "curated":
                def_pg, def_anchor = e["def"]
                sub: list[str] = [
                    f'<span class="idx-sub"><span class="idx-sub-lead">definition of:</span> '
                    f'{_anchored_locator(def_pg, def_anchor)}</span>'
                ]
                if e["examples"]:
                    ex_links = " ".join(_anchored_locator(pg, anc) for pg, anc in e["examples"])
                    sub.append(
                        f'<span class="idx-sub"><span class="idx-sub-lead">examples of:</span> '
                        f'{ex_links}</span>'
                    )
                rows.append(
                    f'<li class="idx-concept"><span class="idx-term">{inline(e["term"])}</span>'
                    f'<span class="idx-subs">{"".join(sub)}</span></li>'
                )
            else:
                links = ", ".join(
                    f'<a href="{pg["slug"]}.html">{html.escape(_index_ref_label(pg))}</a>'
                    for pg in e["refs"]
                )
                rows.append(
                    f'<li><span class="idx-term">{inline(e["term"])}</span> '
                    f'<span class="idx-refs">{links}</span></li>'
                )
        rows.append("</ul>")

    header = (
        '<header class="chap"><div class="kicker">Back Matter</div>'
        "<h1>Index</h1></header>"
    )
    intro = (
        "<p>A term index over the chapters and the appendix. A curated concept entry leads with the paragraph "
        "that <em>defines</em> it and the paragraphs that <em>exemplify</em> it; a plain term entry links the "
        "pages where it appears, capped so the index leads with the significant sites.</p>"
    )
    # Word counts stay a build-time report (printed to stdout), NOT shipped onto the page — a reader of the
    # published book should meet the ideas, not the manuscript's length. `word_counts` is still computed for
    # the stdout tool-report; it is deliberately not rendered here.
    body = header + intro + '<div class="idx idx-terms">' + "\n".join(rows) + "</div>"
    foot = f'<div class="book-foot">{html.escape(COPYRIGHT)}</div>'
    # The term index gets a chapter-nav bar at the bottom (Material supplies the top nav in the web
    # shell). It IS the Index, so no self-linking Index pill — forward to its back-matter siblings.
    nav_bar = _render_chapnav(
        [("« Table of contents", "index.html", "Table of contents")],
        "Index",
        [(f"{_FIGURES_GALLERY_SLUG.capitalize()} »", f"{_FIGURES_GALLERY_SLUG}.html", "Figures gallery"),
         ("Bibliography »", f"{_BIBLIOGRAPHY_SLUG}.html", "Bibliography")],
    )
    return body + nav_bar + foot


# ─────────────────────────── Book length — auto-computed word counts ───────────────────────────
# Count the words a READER READS, computed fresh every build from each page's RENDERED prose (so the
# published number can never drift from the text). The prose count strips, in order:
#   1. fenced code + mermaid blocks (rendered as <pre>…</pre>) — a reader doesn't "read" a diagram/listing;
#   2. figure/table captions and complete inline SVGs — diagram labels and SVG styles aren't prose;
#   3. every remaining HTML tag — leaving the visible words, which are then whitespace-tokenized.
# The breakdown splits BODY (front matter + Parts 1–5 + back matter, per-Part subtotals) from APPENDIX (the
# A/B/C GoF pattern Parts + Appendix D stacks + Appendix E recipe, per-letter subtotals); TOTAL = body + app.

# <pre>…</pre> holds a rendered code OR mermaid fence. Captions and inline SVGs also carry non-prose
# content, including diagram labels, styles, and alternate text. Drop them before tokenizing. Non-greedy,
# DOTALL so a multi-line block is removed whole.
_PRE_BLOCK_RE = re.compile(r"<pre\b.*?</pre>", re.S | re.I)
_CAPTION_RE = re.compile(r"<(figcaption|caption)\b.*?</\1>", re.S | re.I)
_SVG_TAG_RE = re.compile(r"<(/?)svg\b[^>]*>", re.S | re.I)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def _strip_svg_blocks(rendered: str) -> str:
    """Exclude complete diagrams, including SVGs containing nested SVG viewports."""
    kept = []
    depth = 0
    cursor = 0
    for tag in _SVG_TAG_RE.finditer(rendered):
        if tag[1]:
            if depth:
                depth -= 1
                if depth == 0:
                    cursor = tag.end()
        else:
            if depth == 0:
                kept.append(rendered[cursor:tag.start()])
                kept.append(" ")
            if tag[0].rstrip().endswith('/>'):
                if depth == 0:
                    cursor = tag.end()
            else:
                depth += 1
    if depth == 0:
        kept.append(rendered[cursor:])
    return ''.join(kept)


def _prose_word_count(body_md: str) -> int:
    """Word count of one page's reader-facing prose. Render the markdown to HTML (same renderer the site
    ships), strip code/mermaid <pre> blocks, captions, and complete SVG diagrams, then strip the remaining
    tags and count whitespace-delimited tokens. Counts the words a reader actually reads — not code,
    diagrams, or caption/alt text."""
    rendered = md_to_html(body_md)
    rendered = _HTML_COMMENT_RE.sub(" ", rendered)
    rendered = _PRE_BLOCK_RE.sub(" ", rendered)
    rendered = _CAPTION_RE.sub(" ", rendered)
    rendered = _strip_svg_blocks(rendered)
    text = _HTML_TAG_RE.sub(" ", rendered)
    text = html.unescape(text)
    return len(text.split())


def _appendix_letter(pg: dict) -> str:
    """The appendix letter (A–E) a rendered appendix page belongs to, read from its `part_title`
    ('Appendix C — Product patterns' → 'C'). Falls back to '?' — should not happen for an appendix page."""
    m = re.search(r"Appendix\s+([A-Z])\b", pg.get("part_title", ""))
    return m.group(1) if m else "?"


class WordCounts(NamedTuple):
    body_parts: list[tuple[str, int]]      # (Part display label, word count) in reading order
    body_total: int
    appendix_letters: list[tuple[str, int]]  # (Appendix-letter label, word count) in reading order
    appendix_total: int
    total: int


def compute_word_counts(chapters: list[dict]) -> WordCounts:
    """Compute the BODY / APPENDIX / TOTAL word breakdown from the rendered prose of every page. BODY groups
    by Part (front matter, Parts 1–5, back matter — per-Part subtotals in reading order); APPENDIX groups by
    appendix letter (A/B/C pattern Parts, D stacks, E recipe — per-letter subtotals). Fresh every build."""
    body_by_part: dict[int, int] = {}
    body_part_order: list[int] = []
    body_title: dict[int, str] = {}       # part -> its display title (for the dynamic back-matter part)
    body_is_matter: dict[int, bool] = {}  # part -> is this an unnumbered matter part (no "Part N — " label)
    app_by_letter: dict[str, int] = {}
    app_letter_order: list[str] = []
    for pg in chapters:
        wc = _prose_word_count(pg["body_md"])
        if pg.get("is_appendix") or pg.get("is_appendix_divider"):
            # The appendices mode-marker counts under APPENDIX (its own labelled line), not as a body Part.
            letter = "Appendices divider" if pg.get("is_appendix_divider") else _appendix_letter(pg)
            if letter not in app_by_letter:
                app_by_letter[letter] = 0
                app_letter_order.append(letter)
            app_by_letter[letter] += wc
        else:
            part = pg["part"]
            if part not in body_by_part:
                body_by_part[part] = 0
                body_part_order.append(part)
                body_title[part] = pg.get("part_title", "")
                body_is_matter[part] = bool(pg.get("is_matter"))
            body_by_part[part] += wc

    body_parts = [((_PART_TITLES.get(p, body_title[p]) if (p in _MATTER_PARTS or body_is_matter[p])
                    else f"Chapter {p} — {_PART_TITLES.get(p, '')}"), body_by_part[p])
                  for p in body_part_order]
    body_total = sum(body_by_part.values())
    appendix_letters = [(ltr if ltr == "Appendices divider" else f"Appendix {ltr}", app_by_letter[ltr])
                         for ltr in app_letter_order]
    appendix_total = sum(app_by_letter.values())
    return WordCounts(
        body_parts=body_parts,
        body_total=body_total,
        appendix_letters=appendix_letters,
        appendix_total=appendix_total,
        total=body_total + appendix_total,
    )


RECOMMENDED_TOTAL_WORDS = 110_000
WORD_COUNT_METHOD = "mage-rendered-prose-v1"
WORD_COUNT_REPORT = HERE / "mage-book-word-counts.json"


def word_counts_as_json(wc: WordCounts, target: int = RECOMMENDED_TOTAL_WORDS) -> dict:
    """Serialize the already-computed count; this does not count or render again."""
    return {
        "version": 1,
        "counting_method": WORD_COUNT_METHOD,
        "target_scope": "total_including_appendices",
        "recommended_total_words": target,
        "headroom_words": target - wc.total,
        "total_over_recommendation": wc.total - target,
        "total_pct_of_recommendation": round(100.0 * wc.total / target, 1),
        "over_recommendation": wc.total > target,
        "methodology": {
            "unit": "whitespace-delimited tokens in rendered reader-facing prose, including rendered citation notes",
            "excludes": ["code and Mermaid blocks", "figure and table captions",
                         "complete SVG diagrams", "HTML tags and comment metadata", "image alt text"],
            "body_scope": "All non-appendix pages, including front matter, chapters, conclusion, and back matter",
            "appendix_scope": "Appendix pages grouped by letter",
        },
        "body_parts": [{"label": label, "words": n} for label, n in wc.body_parts],
        "body_total": wc.body_total,
        "appendix_letters": [{"label": label, "words": n} for label, n in wc.appendix_letters],
        "appendix_total": wc.appendix_total,
        "total": wc.total,
    }


def _write_word_counts(wc: WordCounts, path: pathlib.Path = WORD_COUNT_REPORT) -> None:
    """Persist the build's counts deterministically, without timestamps or a second counter."""
    path.write_text(json.dumps(word_counts_as_json(wc), indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def _print_word_counts(wc: WordCounts, target: int = RECOMMENDED_TOTAL_WORDS) -> None:
    """Print the word-count breakdown to stdout, so `catalog.py build` / the deploy REPORTS it (the repo's
    'tools report their results' discipline). A stable, greppable shape (`  BODY  <part> : <n>`)."""
    print("book word count (rendered prose; code/diagrams/captions excluded):")
    print("  BODY (narrative):")
    for label, n in wc.body_parts:
        print(f"    {label:<48} {n:>7,}")
    print(f"    {'BODY subtotal':<48} {wc.body_total:>7,}")
    print("  APPENDIX:")
    for label, n in wc.appendix_letters:
        print(f"    {label:<48} {n:>7,}")
    print(f"    {'APPENDIX subtotal':<48} {wc.appendix_total:>7,}")
    print(f"  {'TOTAL':<50} {wc.total:>7,}")
    print(f"  TOTAL target (including appendices): {target:,}; "
          f"headroom: {target - wc.total:+,} words")


# ─────────────────────────── PDF print edition (opt-in `--pdf`) ──────────────────────────────────
# The book PDF is a SECOND, opt-in build path that projects the SAME typed book IR the web build walks —
# but to a print-native Typst document, which `typst compile` lays out to PDF. One IR, two projections
# (HTML web + Typst print), so the PDF cannot diverge from the web book. The default `build()` is the fast
# web build and stays untouched; `--pdf` (see `build_pdf`) renders the print edition. The float-numbering,
# caption, and cross-reference helpers below are shared by BOTH projections.


# A "float" is a numbered display block — a figure or a table. Figures render as `<figure
# class="book-figure…">` (an SVG `<!-- figure: -->` directive or a standalone mermaid diagram); tables
# render as `<table>`. The `catalogue-embed` iframe is EXCLUDED: it `display:none`s in print, so numbering
# it would leave a phantom gap in the printed book's figure sequence (web/print would disagree). Both get a
# monotonic label and an `id` the front-matter list of floats links to.
_FLOAT_RE = re.compile(
    r'(?P<fig><figure class="book-figure(?![^"]*catalogue-embed)[^"]*"[^>]*>.*?</figure>)'
    r'|(?P<tbl><table\b(?![^>]*\bmeta-card\b)[^>]*>.*?</table>)', re.S)
_DATA_SHORT_RE = re.compile(r'data-short="([^"]*)"')
_DATA_LABEL_RE = re.compile(r'data-label="([^"]*)"')


def _split_caption_md(md: str) -> tuple[str, str | None]:
    r"""Split a caption's markdown at a trailing `[short: …]` marker into (display, short) — the LaTeX
    `\caption[short]{long}` idea in ONE authored string, so the full caption and its list-of-floats short
    form share a single source of truth. Returns short=None when the marker is absent."""
    m = re.search(r"\s*\[short:\s*(.+?)\s*\]\s*$", md, re.I | re.S)
    if m:
        return md[: m.start()].rstrip(), m.group(1).strip()
    return md, None


def _derive_short(display_md: str) -> str:
    """Fallback short caption when none is declared: the caption's first sentence/clause, length-capped."""
    plain = re.sub(r"[*_`]", "", " ".join(display_md.split())).strip()
    first = re.split(r"(?<=[.:])\s", plain, maxsplit=1)[0].strip().rstrip(".:")
    return (first[:77].rsplit(" ", 1)[0] + "…") if len(first) > 80 else first


def _caption_el(tag: str, caption_md: str, extra_class: str = "") -> str:
    """Render a <figcaption>/<caption> holding the FULL caption inline plus a `data-short` attribute (the
    declared or derived short form) that the numbering pass harvests for the list of floats."""
    display, short = _split_caption_md(" ".join(caption_md.split()))
    short = short or _derive_short(display)
    cls = f' class="{extra_class}"' if extra_class else ""
    return f'<{tag}{cls} data-short="{html.escape(short, quote=True)}">{inline(display)}</{tag}>'


def _chapter_id(c: "dict") -> str:
    """The chapter's reader-facing locator that floats number against. Body chapters use `<part>.<chapter>`
    (e.g. "1.3"), so a figure reads "Figure 1.3-1"; the id it derives (`fig-1-3-1`, dots→dashes for a
    selector-safe id) is unique within the page and, because the (part, chapter) pair is unique per chapter,
    across a single-document build too.

    An appendix chapter may carry an explicit `fig_prefix` — its reader-facing appendix locator ("A.3",
    "B.11") — which takes precedence over `<part>.<chapter>`. This is the D80 fix: the legacy appendix set a
    `chapter` sort key of `family_n*100 + i + 1` purely for ordering, which then leaked into figure locators
    as garbage like "8.608-1". Routing appendix figures off the DERIVED, monotonic `fig_prefix` yields
    "Figure A.3-1" / "Figure B.11-1" instead. Chapters without `fig_prefix` (every body chapter, and the
    legacy appendix) fall back to `<part>.<chapter>` unchanged, so this cannot alter their numbering."""
    fig_prefix = c.get("fig_prefix")
    if fig_prefix:
        return fig_prefix
    return f'{c["part"]}.{c["chapter"]}'


def _floats_unnumbered(c: "dict") -> bool:
    """True for a chapter whose floats carry NO number: the appendix Part dividers. Their internal
    part counter ("9", "17") appears nowhere on the page, so a "Table 17.0-1" label reads as an
    arbitrary ordinal — the where-to-look tables on those pages keep their captions but drop the
    number, the id, and their list-of-floats entry (nothing cross-references them). Backmatter pages
    with a real float instead carry a visible-identity `fig_prefix` (see `build_backmatter_chapters`)."""
    return bool(c.get("is_appendix_divider"))


def _float_id(kind: str, num: str) -> str:
    """The selector-safe id/anchor for a float: `fig-1-3-1` from num `1.3-1`. The DISPLAY label keeps the
    period ("Figure 1.3-1"); the id must not (an HTML id with a `.` is not a valid CSS/querySelector token,
    which the html-validate `valid-id` rule rejects). Every id, `[ref:]` anchor, and list-of-floats href
    goes through here so the generator and the resolver share ONE dotted→dashed scheme."""
    return f"{kind}-{num.replace('.', '-')}"


def _number_floats(body: str, chapter_id: str, fig_n: int, tbl_n: int,
                   collect: "list[dict] | None" = None, slug: str | None = None,
                   label_sink: "dict[str, dict] | None" = None) -> tuple[str, int, int]:
    """Prepend a CHAPTER-RELATIVE, ctrl-f-able "Figure <chapter>-N."/"Table <chapter>-N." label to every
    figure/table caption in document order, give each an `id` (`fig-<chapter>-N`/`tbl-<chapter>-N`) the list
    of floats links to, and — when `collect` is given — record each captioned float's {kind, num, short,
    slug, html} for that list (`html` is the float's fully-numbered fragment VERBATIM — id, "Figure N."
    label, inlined SVG/img, and caption already baked in — so a consumer like the figures gallery can splice
    it in with no re-render). When `label_sink` is given, record each `data-label`-carrying float's
    key→{kind, num, slug} so `[ref:key]` cross-references resolve to "Figure <chapter>-N"/"Table
    <chapter>-N". `num` is the full chapter-relative locator STRING (e.g. "1.3-1"); `chapter_id` is the
    owning chapter's `<part>.<chapter>` identifier and `fig_n`/`tbl_n` RESET to 1 per chapter (the caller
    threads them within one chapter only). Numbers are DERIVED from reading-order position within the
    chapter, never hand-authored. Returns (numbered_body, next_fig_n, next_tbl_n)."""

    def _harvest(frag: str, kind: str, num: str) -> None:
        if collect is not None:
            ds = _DATA_SHORT_RE.search(frag)
            if ds and ds.group(1):
                # `data-short` is HTML-escaped (an attribute value, written via `html.escape` in
                # `_caption_el`). The one consumer — the list-of-figures builder — embeds this short form in
                # markdown that is rendered through `inline()`, which escapes AGAIN. Storing the escaped
                # string double-escaped it (`model's` → `model&amp;#x27;s`). Store the RAW short so the list
                # renders it exactly ONCE, the same way the in-text figcaption renders its caption via `inline`.
                collect.append({"kind": kind, "num": num, "short": html.unescape(ds.group(1)),
                                "slug": slug, "html": frag})
        if label_sink is not None:
            dl = _DATA_LABEL_RE.search(frag)
            if dl and dl.group(1):
                label_sink[dl.group(1)] = {"kind": kind, "num": num, "slug": slug}

    def _repl(m: "re.Match[str]") -> str:
        nonlocal fig_n, tbl_n
        if m.group("fig"):
            frag, num = m.group("fig"), f"{chapter_id}-{fig_n}"
            fig_n += 1
            frag = frag.replace("<figure ", f'<figure id="{_float_id("fig", num)}" ', 1)
            label = f'<span class="fig-label">Figure {num}.</span> '
            if "<figcaption" in frag:
                frag = re.sub(r"(<figcaption\b[^>]*>)", lambda mm: mm.group(1) + label, frag, count=1)
            else:
                frag = frag.replace(
                    "</figure>",
                    f'<figcaption class="fig-label-only"><span class="fig-label">Figure {num}.</span>'
                    "</figcaption></figure>", 1)
            _harvest(frag, "fig", num)
            return frag
        frag, num = m.group("tbl"), f"{chapter_id}-{tbl_n}"
        tbl_n += 1
        frag = frag.replace("<table", f'<table id="{_float_id("tbl", num)}"', 1)
        label = f'<span class="tbl-label">Table {num}.</span> '
        if "<caption" in frag:
            frag = re.sub(r"(<caption\b[^>]*>)", lambda mm: mm.group(1) + label, frag, count=1)
        else:
            frag = re.sub(
                r"(<table\b[^>]*>)",
                lambda mm: mm.group(1) + f'<caption class="tbl-label-only"><span class="tbl-label">'
                f"Table {num}.</span></caption>", frag, count=1)
        _harvest(frag, "tbl", num)
        return frag

    return _FLOAT_RE.sub(_repl, body), fig_n, tbl_n


# Float-only consumers (including the introduction gate) retain their vocabulary.
_XREF_RE = re.compile(r"\[ref:\s*([a-z0-9][a-z0-9-]*)\]")
_ALL_XREF_RE = re.compile(r"\[ref:\s*([^\]\s]+)\]")


def _resolve_xrefs(body: str, ref_map: "dict[str, dict]", for_print: bool) -> str:
    """Resolve symbolic float and section references; reject unknown destinations.

    Qualified native labels must not bypass validation and leak into HTML/EPUB.
    """
    def _repl(m: "re.Match[str]") -> str:
        key = m.group(1)
        e = ref_map.get(key)
        if e is None:
            raise SystemExit(
                f"[ref:{key}]: no matching float, chapter, or heading — check the destination label")
        if e["kind"] == "section":
            href = f'#{e["anchor"]}' if for_print else e["slug"] + '.html'
            if not for_print and e["anchor"]:
                href += '#' + e["anchor"]
            return f'<a class="xref" href="{html.escape(href, quote=True)}">{html.escape(e["text"])}</a>'
        word = "Figure" if e["kind"] == "fig" else "Table"
        anchor = _float_id(e["kind"], e["num"])
        href = f'#{anchor}' if for_print else f'{e["slug"]}.html#{anchor}'
        return f'<a class="xref" href="{html.escape(href, quote=True)}">{word}&nbsp;{e["num"]}</a>'
    return _ALL_XREF_RE.sub(_repl, body)


# `[appendix: <slug>]` — a SYMBOLIC cross-reference to an appendix. The prose names the appendix by its
# STABLE PAGE SLUG (`appendix-skill-recipe`), never by its LETTER; the letter is resolved at build from the
# target page's own `part_title` ("Appendix E — …" → "E"). So re-lettering the appendices (the E→D shift a
# restructure makes) updates every reference with no prose edit — the letter lives nowhere in the narrative
# source. Joins the inline bracket family (`[ref:]`, `[data:]`, `[cite:]`), but unlike `[ref:]` (a float
# reference Typst resolves via its own `@label` machinery) it rewrites to a plain markdown link BEFORE the
# inline pass, so the HTML and Typst projections then treat it as an ordinary link — one resolution, two
# surfaces. The slug matches the same `[a-z0-9-]` shape a page slug uses.
_APPENDIX_REF_RE = re.compile(r"\[appendix:\s*([a-z0-9][a-z0-9-]*)\]")


def _appendix_letter_map(chapters: "list[dict]") -> "dict[str, str]":
    """`{appendix-page-slug: letter}` for every appendix page, the letter DERIVED at build from the page's
    `part_title` ("Appendix E — How to Write a Skill" → "E"). Built AFTER the appendix pages are assembled,
    so it reflects the appendices' current lettering; a `[appendix: <slug>]` reference reads its letter here
    rather than hardcoding it in prose. A page whose `part_title` carries no "Appendix <L>" is skipped (it
    contributes no resolvable target)."""
    amap: dict[str, str] = {}
    for c in chapters:
        if not c.get("is_appendix"):
            continue
        m = re.search(r"Appendix\s+([A-Z])", c.get("part_title", ""))
        if m:
            amap[c["slug"]] = m.group(1)
    return amap


def _resolve_appendix_refs_md(md: str, amap: "dict[str, str]",
                              bare_page: "dict[str, tuple[str, str]]",
                              web_map: "dict[str, str]") -> str:
    """Rewrite every `[appendix: <slug>]` marker to a plain markdown link, resolved once the appendix letters
    are known and BEFORE the inline renderer, so both the HTML build (`inline` → `<a>`) and the Typst build
    (`inline_typst` → `#link`) render it through their ordinary link path — the reference cannot diverge
    between surfaces. Three slug forms resolve, in order:

    - A **page slug** (`appendix-skill-recipe`, `appendix-b-pdf-model`) → `[Appendix <letter>](<slug>.html)`
      via `amap`. This is the form the main narrative authors.
    - A **bare flagship mechanism slug** (`executable-source-of-truth`) — the form a Flagship Note author
      naturally writes to point at a sibling note → its in-book page `[Appendix <letter>](<page-slug>.html)`.
    - A **bare non-flagship mechanism slug** (`reflection-facet-substrate`, a valid catalogue entry the print
      appendix omits) → its live WEB catalogue entry `[online](<web-url>)`, the same flagship→in-book /
      non-flagship→web rule the chapter-body links and the web-index follow.

    A slug in none of the three is a rotted reference and fails loud, exactly as a dangling `[ref:]` does —
    it must stop the build, never ship as literal `[appendix:foo]` text."""
    def repl(m: "re.Match[str]") -> str:
        slug = m.group(1)
        letter = amap.get(slug)
        if letter is not None:
            return f"[Appendix {letter}]({slug}.html)"
        page = bare_page.get(slug)
        if page is not None:
            page_slug, page_letter = page
            return f"[Appendix {page_letter}]({page_slug}.html)"
        web = web_map.get(slug)
        if web is not None:
            return f"[online]({web})"
        known = ", ".join(sorted(amap)) or "(no appendix pages in this build)"
        raise SystemExit(
            f"[appendix: {slug}] names no appendix page or catalogue entry — known appendix slugs: {known}")
    return _APPENDIX_REF_RE.sub(repl, md)


def _bare_flagship_page_map(chapters: "list[dict]") -> "dict[str, tuple[str, str]]":
    """`{bare-mechanism-slug: (page-slug, letter)}` for every in-book appendix page whose slug carries the
    `appendix-<letter>-<mechanism>` shape, so a Flagship Note may cross-reference a sibling by its bare
    mechanism slug (`[appendix: pdf-model]`) and resolve to that mechanism's in-book page. The letter is
    DERIVED from the page's `part_title`, matching `_appendix_letter_map`; a page without an `Appendix <L>`
    title contributes nothing."""
    out: dict[str, tuple[str, str]] = {}
    for c in chapters:
        if not c.get("is_appendix"):
            continue
        m = re.search(r"Appendix\s+([A-Z])", c.get("part_title", ""))
        if not m:
            continue
        mm = re.match(r"appendix-[a-z]-(.+)$", c["slug"])
        if mm:
            out[mm.group(1)] = (c["slug"], m.group(1))
    return out


def _collect_section_refs(chapters: list[dict]) -> dict[str, dict]:
    """Resolve native chapter/heading labels from the same records that render HTML.

    Numbered headings use their display number; unnumbered headings use their
    title. Give referenced automatic headings explicit IDs so MkDocs and EPUB
    share a stable target independent of displayed numbering.
    """
    wanted = {key for c in chapters for key in _ALL_XREF_RE.findall(c["body_md"])}
    refs = {}
    for c in chapters:
        slug = c["slug"]
        prefix = _chap_ref(c).removeprefix("§")
        appendix = re.match(r"^([A-Z]\.\d+)\b", c["chapter_title"])
        if appendix:
            prefix = appendix[1]
        title = ("Section " + prefix if prefix else
                 "Chapter " + str(c["part"]) if c.get("is_part_page") else
                 c["chapter_title"])
        refs["chapter:" + slug] = dict(kind="section", slug=slug, anchor="", text=title)
        count = 0
        for block in _split_blocks(c["body_md"]):
            match = re.fullmatch(r"(#{2,6}) ([^\n]+)", block.strip())
            if not match:
                continue
            level, raw = match.groups()
            if level == "##" and not _heading_unnumbered(raw):
                count += 1
            visible, attr = _heading_anchor(raw)
            anchor = (html.unescape(re.search(r'id="([^"]+)"', attr)[1]) if attr else
                      re.sub(r"[^a-z0-9_-]+", "-", visible.lower()).strip("-"))
            key = slug + ":heading:" + anchor
            if key not in wanted:
                continue
            text = "Section " + prefix + "." + str(count) if prefix and level == "##" and not _heading_unnumbered(raw) else visible
            refs[key] = dict(kind="section", slug=slug, anchor=anchor, text=text)
            if not attr:
                c["body_md"] = c["body_md"].replace(block, level + " " + visible + " {#" + anchor + (" .unnumbered" if _heading_unnumbered(raw) else "") + "}")
    return refs


def _collect_floats(chapters: list[dict], page_anchor_maps: dict) -> "tuple[list[dict], dict[str, dict]]":
    """Render every chapter once (mermaid SVG is cached) and number its floats in reading order, returning
    (ordered captioned floats for the list of figures/tables, label→{kind,num,slug} map for [ref:] xrefs).
    The per-chapter numbering in the per-chapter page build RESETS the SAME counters at each chapter over the
    SAME reading order, so a float's list number equals its printed 'Figure <chapter>-N.' / 'Table
    <chapter>-N.' and its `[ref:]` number."""
    entries: list[dict] = []
    labels: dict[str, dict] = {}
    for c in chapters:
        if _floats_unnumbered(c):
            continue  # divider-page floats are unnumbered — no list entry, no [ref:] target
        # Gallery captions retain the source page's citation numbers and namespace.
        # Auxiliary renders must not leak whichever chapter last set the global state.
        _number_citations(c["slug"], c["body_md"], end_references=True)
        body = md_to_html(c["body_md"], anchor_map=page_anchor_maps.get(c["slug"]))
        # Chapter-relative: counters reset to 1 at EACH chapter; the label carries the chapter id.
        _number_floats(body, _chapter_id(c), 1, 1, collect=entries, slug=c["slug"], label_sink=labels)
    return entries, labels


def _list_of_floats_chapter(entries: list[dict], for_print: bool) -> dict:
    """Generate the front-matter "List of Figures and Tables" chapter from collected floats. Entries link
    to each float by its `id`; the visible text is the SHORT caption (the list wants scannable labels, not
    the full sentence). Web links cross to the owning chapter page; print links are same-document."""
    def _lines(kind: str, word: str) -> list[str]:
        rows = [e for e in entries if e["kind"] == kind]
        if not rows:
            return []
        out = [f"## {word}s", ""]
        for e in rows:
            anchor = _float_id(kind, e["num"])
            href = f'#{anchor}' if for_print else f'{e["slug"]}.html#{anchor}'
            out.append(f'- [{word} {e["num"]}]({href}) — {e["short"]}')
        out.append("")
        return out

    # The Figures Gallery is a WEB-ONLY generated page (no Typst/print projection); only link it from the
    # web build's intro, so the print edition (`for_print=True`) never ships a dangling `figures.html` href.
    gallery_note = (
        " Every figure, rendered in full with its caption, also lives on the "
        f"[Figures Gallery]({_FIGURES_GALLERY_SLUG}.html) — a one-page visual review of the whole book."
    ) if not for_print else ""
    body_md = "\n".join(
        [f"The figures and tables of this book, in order. Each links to where it appears.{gallery_note}", ""]
        + _lines("fig", "Figure") + _lines("tbl", "Table")
    ).strip()
    return {
        "slug": _GENERATED_PAGE_SLUGS[0], "part": 0, "part_title": _PART_TITLES.get(0, ""),
        "chapter": 99, "chapter_title": "List of Figures and Tables",
        "body_md": body_md, "is_matter": True, "mermaid": False, "list_of_floats": True,
    }


# Pages the build writes BEYOND chapter/appendix discovery. Declared once so the two build paths that
# insert them and the tracked-HTML test that expects them share ONE source of truth (an ad-hoc insertion
# that the test's discovery never saw is exactly the orphan this centralization prevents).
_GENERATED_PAGE_SLUGS = ("list-of-figures", "contents")


def _with_contents(chapters):
    chapters = list(chapters)
    # Use the book's reading order for both the Contents page and its links.
    contents_rows = []
    for record in chapters:
        label = _pager_label(record)
        if record.get("is_part_page"):
            label = f'Chapter {record["part"]}: {record["part_title"]}'
        contents_rows.append(f'- [{label}]({record["slug"]}.html)')
    contents_rows.extend([f'- [Index]({BOOK_INDEX_SLUG}.html)', f'- [Bibliography]({_BIBLIOGRAPHY_SLUG}.html)'])
    ack_index = next(i for i, record in enumerate(chapters) if record["slug"] == "0.0-acknowledgments")
    chapters.insert(ack_index + 1, {
        "slug": "contents", "part": 0, "part_title": chapters[ack_index]["part_title"],
        "chapter": 0, "chapter_title": "Contents", "is_matter": True,
        "body_md": "\n".join(contents_rows), "mermaid": False,
    })
    return chapters


_SVG_ID_RE = re.compile(r'\bid="([A-Za-z][\w:.-]*)"')


def _namespace_element_ids(frag: str, prefix: str) -> str:
    """Rename every `id="…"` defined in `frag` — and every reference to it (`href="#x"`, `url(#x)`,
    `aria-labelledby`, `aria-describedby`, …) — to be namespaced by `prefix`. mermaid-cli derives an SVG's
    root id (and everything under it — gradients, arrowheads, per-node ids) from a hash of the DIAGRAM
    SOURCE, so two different chapters that happen to embed the identical diagram render identical ids; that
    is harmless on their own per-chapter pages (each page only ever holds one copy) but collides the moment
    both copies land on ONE page — exactly what the figures gallery does. Replacing every id (longest first,
    so a short id is never rewritten while it is still a substring of a longer one still pending its own
    exact-match rewrite) in a single pass keeps every internal `<defs>`/`fill`/`aria-*` reference intact."""
    ids = sorted(set(_SVG_ID_RE.findall(frag)), key=len, reverse=True)
    if not ids:
        return frag
    mapping = {i: f"{prefix}-{i}" for i in ids}
    pattern = re.compile("|".join(re.escape(i) for i in ids))
    return pattern.sub(lambda m: mapping[m.group(0)], frag)


def build_figures_page(chapters: list[dict], entries: list[dict]) -> str:
    """Render `figures.html` — a standalone gallery of every FIGURE in the book, in reading order, each
    followed by its full caption and an `<hr>` divider (the quick "review every figure in one place" view).
    Each figure's markup — including its inlined SVG (title/desc intact) or `<img>`, id, "Figure N." label,
    and caption — is reused VERBATIM from `entries["html"]` (the same fully-numbered fragment `_collect_
    floats` already rendered for the List of Figures and Tables), so a figure here is byte-identical to its
    chapter rendering: no second render pass, no risk of drifting from what the chapter actually ships. Each
    figure's internal ids are namespaced (`_namespace_element_ids`) by its own float id before splicing, so
    two chapters that happen to embed the SAME diagram (identical mermaid content-hash → identical ids)
    don't collide once both land on this one page."""
    title_by_slug = {c["slug"]: c for c in chapters}
    figs = [e for e in entries if e["kind"] == "fig"]

    def _gallery_item(e: dict) -> str:
        src = title_by_slug.get(e["slug"])
        anchor = _float_id("fig", e["num"])
        fig_html = _namespace_element_ids(e["html"], anchor)
        # The gallery has no Works Cited of its own. Follow a caption citation
        # to the reference on the page whose numbering produced it.
        source_page = html.escape(e["slug"], quote=True) + ".html"
        fig_html = re.sub(r'href="(#wc-[^"]+)"',
                          lambda m: f'href="{source_page}{m[1]}"', fig_html)
        from_label = _pager_label(src) if src else e["slug"]
        from_link = (
            f'<p class="gallery-source">From <a href="{html.escape(e["slug"], quote=True)}.html#{anchor}">'
            f'{html.escape(from_label)}</a></p>'
        )
        return f'<section class="gallery-item">{fig_html}{from_link}</section>'

    # Two REGISTERS live in one gallery: the book-proper chapter figures are hand-drawn to the house
    # palette; the appendix pattern pages carry lighter schematic diagrams. Section the gallery by the
    # source chapter's `is_appendix` flag so the two registers don't shuffle together — a reader scanning
    # the visuals sees the deliberate style shift, not an inconsistency. Every figure still appears.
    chapter_figs = [e for e in figs if not (title_by_slug.get(e["slug"]) or {}).get("is_appendix")]
    appendix_figs = [e for e in figs if (title_by_slug.get(e["slug"]) or {}).get("is_appendix")]

    def _group(heading: str, blurb: str, group: list[dict]) -> str:
        if not group:
            return ""
        inner = "<hr>".join(_gallery_item(e) for e in group)
        return (
            '<section class="gallery-group">'
            f"<h2>{html.escape(heading)}</h2>"
            f'<p class="gallery-group-note">{blurb}</p>'
            f'<div class="gallery">{inner}</div></section>'
        )

    header = (
        '<header class="chap"><div class="kicker">Front Matter</div>'
        "<h1>Figures Gallery</h1></header>"
    )
    intro = (
        f"<p>Every figure in the book — {len(figs)} in all — gathered here in reading order, each with its "
        "full caption. A quick way to review the book's visuals in one place; every figure links back to "
        "where it appears in the text. The chapter figures come first; the appendix pattern pages follow "
        "in a lighter schematic style. (See also the "
        f'<a href="{_GENERATED_PAGE_SLUGS[0]}.html">List of Figures and Tables</a> for tables, and a '
        "scannable index of short captions.)</p>"
    )
    body = (
        header + intro
        + _group("Chapter figures", "The book-proper figures, hand-drawn to the house palette.",
                 chapter_figs)
        + _group("Appendix schematics",
                 "Diagrams from the pattern-catalogue appendix, drawn in a lighter reference style.",
                 appendix_figs)
    )
    foot = f'<div class="book-foot">{html.escape(COPYRIGHT)}</div>'
    nav_bar = _static_nav_html(
        "Figures Gallery",
        fwd_extra=[("List of Figures and Tables »", f"{_GENERATED_PAGE_SLUGS[0]}.html",
                    "List of Figures and Tables")],
    )
    provenance = (
        "<!-- GENERATED by book/build_book.py (build_figures_page) — DO NOT EDIT. Regenerate via "
        "python3 book/build_book.py or python3 catalog.py build. -->"
    )
    return provenance + body + nav_bar + foot


def expected_page_slugs() -> set[str]:
    """Single source of truth for every page slug the web build produces: chapter + appendix discovery,
    the generated front-matter pages (`_GENERATED_PAGE_SLUGS`), the two index pages, the hand-authored
    catalogue figure, and the figures gallery. The emitter's URL-parity gate and the suite's
    emitted-tree check consume THIS, so their expectation cannot drift from what the build produces —
    the guard against a build-writes-it-but-the-gate-doesn't-know-it orphan (and, across the C3 swap,
    the proof that every published `/book/mage-book/<slug>.html` URL survives)."""
    chapters = _discover_chapters(_load_metrics())
    chapters += build_appendix_chapters(next_part=max(c["part"] for c in chapters) + 1)
    chapters += build_backmatter_chapters(next_part=max(c["part"] for c in chapters) + 1)
    return ({c["slug"] for c in chapters} | set(_GENERATED_PAGE_SLUGS)
            | {"index", "book-index", _FIGURES_GALLERY_SLUG, _BIBLIOGRAPHY_SLUG})


# The rendered PDF is gated on CONTENT INTEGRITY, not just a page count. The failure modes are a runaway
# pagination (the render explodes the book into hundreds of near-empty pages) OR a collapse / truncation
# (the render stops partway, or falls to a handful of pages). A page-count band catches the explosion; a
# text-extraction check catches the truncation — every chapter and part title from the SOURCE OF TRUTH
# (`_discover_chapters()` / `_PART_TITLES`) must appear in the extracted PDF text, plus the cover title and
# a distinctive tail from the last section. Any miss → RENDER FAILURE.
_PDF_PAGE_CEILING = 800
_PDF_PAGE_FLOOR = 50  # a real book render; under this means the render collapsed or truncated
# Shipped-size ceiling: the FINAL (post-repack) PDF must be <= 8 MiB. A dense whole-book render is ~4.3 MB;
# a full-bleed rasterized cover or an un-downsampled image blows this past 30 MB. The gate blocks such a
# bloated PDF from shipping via CI or the local push. Measured on the post-qpdf-repack file (what ships).
_PDF_MAX_BYTES = 8 * 1024 * 1024  # 8 MiB = 8388608 bytes

#: qpdf exits 3 for "operation succeeded with warnings" and still writes a usable file; 2 means a
#: real error. Named because the distinction is the whole reason a warning-only repack is not a
#: failed build.
_QPDF_EXIT_WARNINGS = 3


def qpdf_repack(pdf_out, packed, *, runner=None):
    """Lossless object-stream packing that retains vector artwork and the tag tree.

    Exists as its own function so the EXIT-CODE CONTRACT can be tested without qpdf, a TeX
    toolchain, or CI. qpdf exits 0 on success, 2 on errors, and 3 on "operation succeeded with
    warnings" — on 3 it has written a usable file. Treating every non-zero code as fatal refused the
    whole book build on 261029: CI's pinned LaTeX (kernel 2025-11-01, tagpdf 0.99y) emits duplicate
    `/Group` keys that qpdf reports as ~80 warnings, while LaTeX itself reported zero unapproved
    diagnostics and the packed file was fine.

    The failure could not be reproduced locally and never will be: this host's TeX is a year older
    (kernel 2024-11-01, tagpdf 0.99o) and emits no such keys, so qpdf returns 0 here. That is
    exactly why the contract is pinned by a test with an injected runner rather than by running the
    real build — the environment that triggers it is not the environment the gate runs in.

    Warnings are surfaced and counted rather than swallowed: duplicate keys are a real defect in the
    generated PDF and someone should fix them upstream in the figure inclusion.
    """
    run = runner or (lambda cmd: subprocess.run(cmd, capture_output=True, text=True))
    result = run(['qpdf', '--object-streams=generate',
                  '--stream-data=compress', '--compression-level=9',
                  '--remove-unreferenced-resources=yes', str(pdf_out), str(packed)])
    if result.returncode == _QPDF_EXIT_WARNINGS:
        warnings = [ln for ln in (result.stderr or "").splitlines() if ln.strip()]
        first = warnings[0].strip() if warnings else "(none captured)"
        print(f"qpdf: packed with {len(warnings)} warning(s) — file is usable; first: {first}",
              flush=True)
    elif result.returncode:
        packed.unlink(missing_ok=True)
        raise RuntimeError(f'qpdf packing failed (exit {result.returncode}): '
                           + (result.stderr or "").strip())
    packed.replace(pdf_out)


_BOOK_TITLE = _BOOK_MANIFEST["title"]  # single source: the manifest, so the title can't drift across surfaces
_BOOK_SUBTITLE = _BOOK_MANIFEST.get("subtitle", "")  # empty renders/asserts nothing


def _pdf_page_count(pdf_path: pathlib.Path) -> int:
    """Count pages in a PDF. Prefers `pdfinfo` (poppler) which handles object-stream-compressed PDFs
    (qpdf --object-streams=generate packs the page tree into compressed xref streams so raw byte scans
    miss it). Falls back to raw byte scan for non-compressed PDFs when pdfinfo is absent."""
    import subprocess
    import shutil
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        r = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True)
        if r.returncode == 0:
            for line in r.stdout.splitlines():
                if line.startswith("Pages:"):
                    try:
                        return int(line.split(":", 1)[1].strip())
                    except ValueError:
                        pass
    # Fallback: raw byte scan (works on non-object-stream PDFs; misses pages in compressed xref streams).
    data = pdf_path.read_bytes()
    counts = re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data)
    if counts:
        return max(int(c) for c in counts)
    return len(re.findall(rb"/Type\s*/Page\b", data))


def _run_pdftotext(pdf_path: pathlib.Path, *extra_args: str, purpose: str) -> str:
    """Run poppler `pdftotext` on `pdf_path` and return its stdout, the one seam every PDF-text sensor shares.
    Fails loud (SystemExit) if pdftotext is absent from PATH — `purpose` names the caller in that message — or
    if it exits non-zero. `extra_args` inserts flags (e.g. `-bbox`) before the `<pdf> -` (stdout) argument
    pair; the non-zero-exit message echoes the same flags."""
    if not shutil.which("pdftotext"):
        raise SystemExit(f"pdftotext (poppler) not found on PATH — required for {purpose}")
    argv = ["pdftotext", *extra_args, str(pdf_path), "-"]
    r = subprocess.run(argv, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{' '.join(['pdftotext', *extra_args])} failed (rc={r.returncode}): {r.stderr}")
    return r.stdout


def _extract_pdf_text(pdf_path: pathlib.Path) -> str:
    """Extract the PDF's text via poppler `pdftotext` (on PATH). Returns whitespace-normalized text so a
    title wrapped across two lines in the layout still matches as one run. Fails loud if pdftotext is
    absent (the integrity gate needs it)."""
    stdout = _run_pdftotext(pdf_path, purpose="the PDF content-integrity gate")
    # Rejoin words broken by CSS `hyphens: auto` line-breaks: poppler emits the fragment, a hyphen
    # (ASCII `-`, U+2010 `‐`, or soft-hyphen U+00AD), then a newline. Stripping the break-hyphen makes a
    # tail run like "to start using" match even when reflow hyphenated "using" at the column edge — so a
    # margin/font change cannot make the content-integrity gate false-fail on intact text.
    dehyphenated = re.sub(r"[-‐­]\n", "", stdout)
    return re.sub(r"\s+", " ", dehyphenated)


# ── words-per-page density check ─────────────────────────────────────────────────────────────
# The enforced typographic-density metric, at O'Reilly-class technical density. `pdftotext` writes a
# form-feed (\x0c) between pages; we split on it, apply the SAME hyphen-rejoin as `_extract_pdf_text`,
# and count words per page.
#
# The check: over the FIRST N pages (representative body — the sparse appendix tail is excluded),
# at least _DENSITY_MIN_FRACTION of them must exceed _DENSITY_WORDS_THRESHOLD words. This book is
# figure/table/code/short-chapter-heavy, so even at O'Reilly-dense type only ~68% of the first-100
# pages clear 400 words (book-wide, only ~38% of substantive pages can) — 80% is structurally
# unreachable here without cramping. The 0.50 bar clears the achieved dense build (68%, with margin)
# while decisively failing the airy trade-paperback regression (~11% at 10.25pt/6×9). Below it is bloat.
_DENSITY_FIRST_N_PAGES = 100
_DENSITY_WORDS_THRESHOLD = 400
_DENSITY_MIN_FRACTION = 0.40  # relaxed from 0.50 (author call): density is a house-style preference, not
                              # a correctness gate — figures/tables/short sections legitimately vary it


def _pdf_per_page_word_counts(pdf_path: pathlib.Path) -> list[int]:
    """Word count per page. `pdftotext` emits a form-feed (\\x0c) between pages; split on it, apply the
    same `hyphens: auto` rejoin as `_extract_pdf_text`, then count whitespace-delimited words per page."""
    pages = _run_pdftotext(pdf_path, purpose="the density metric").split("\x0c")
    counts: list[int] = []
    for page in pages:
        dehyphenated = re.sub(r"[-‐­]\n", "", page)
        counts.append(len(re.sub(r"\s+", " ", dehyphenated).split()))
    # Trailing split element is the empty tail after the final form-feed — drop empty trailing pages.
    while counts and counts[-1] == 0:
        counts.pop()
    return counts


def _pdf_per_page_text(pdf_path: pathlib.Path) -> list[str]:
    """Per-page extracted text (whitespace-normalized, folio-stripped, hyphen-rejoined). `pdftotext` emits a
    form-feed (\\x0c) between pages; split on it, drop lines that are only a page-number folio, rejoin words
    broken across a line by hyphenation (soft-hyphen / U+2010 / ASCII), then collapse whitespace. Used by the
    orphaned-heading sensor to test whether a page's ONLY content is a chapter/section title."""
    out: list[str] = []
    for page in _run_pdftotext(pdf_path, purpose="the orphaned-heading sensor").split("\x0c"):
        lines = [ln for ln in page.splitlines()
                 if ln.strip() and not re.fullmatch(r"\d+", ln.strip())]
        dehyphenated = re.sub(r"[-‐­]\n", "", "\n".join(lines))
        out.append(re.sub(r"\s+", " ", dehyphenated).strip())
    return out


def _pdf_orphan_heading_pages(pdf_path: pathlib.Path, chapter_titles: list[str],
                              norm: "Callable[[str], str]") -> list[tuple[int, str]]:
    """Orphaned-heading sensor: pages whose ONLY meaningful content is a chapter/note title, with the body
    flowing to the next page. This is the empty-page-with-only-a-title failure — a keep-together note whose
    heading was stranded, or any section head left last on a page. Returns (page_number, title) for each.

    Detection is exact: a page's whole content, reduced to alphanumerics, must EQUAL a chapter title reduced
    the same way (nothing else on the page). Reducing to alphanumerics sidesteps the line-break hyphenation
    ambiguity — a title that wrapped at a real hyphen ("cross-machine" → "crossmachine") still matches. A
    part/appendix divider carries a Part/family title plus the chapter body, so it never reduces to a single
    chapter title — no false positive. The keep-together title-fold (in the Typst emitter) is the architecture
    that prevents the failure; this is the build-time control that catches any residual."""
    def squish(s: str) -> str:
        return re.sub(r"[^a-z0-9]+", "", norm(s).lower())

    per_page = _pdf_per_page_text(pdf_path)
    title_by_squish = {squish(t): t for t in chapter_titles}
    orphans: list[tuple[int, str]] = []
    for idx, page_text in enumerate(per_page, 1):
        if not page_text:
            continue
        # A title is short; the word guard is a belt to the exact whole-page-equals-a-title signal.
        if len(page_text.split()) <= 30:
            sq = squish(page_text)
            if sq and sq in title_by_squish:
                orphans.append((idx, title_by_squish[sq]))
    return orphans


# ── Caption-orphan sensor ────────────────────────────────────────────────────────────────────────────
# A TABLE caption sits ABOVE its body (`figure.caption(position: top)`), so on a correctly-laid-out page
# the "Table N-N: …" caption line is FOLLOWED by the table's rows. When the caption is the last thing on a
# page — its body pushed to the next page — the keep-together broke: the reader meets "Table N-N: …" with no
# table under it (the 260805 Table 7.2-1 report: caption stranded on one page, body on the next). The
# `#show figure.caption: block(sticky: true, …)` rule is the architecture that prevents it; this is the
# build-time control that catches any residual. A table caption in the -layout text carries a COLON right
# after its number ("Table 7.2-1:"); the list-of-tables page's entries carry an em-dash ("Table 7.2-1 — …")
# and never a table body, so the colon anchor excludes them (a per-page caption-count guard is the belt).
# FIGURES are exempt: their caption sits at the BOTTOM under an atomic (non-breakable) image, so a figure
# caption can never strand from its image — text extraction cannot see the image anyway.
_TABLE_CAPTION_RE = re.compile(r"^\s*Table\s+([A-Za-z0-9.]+-\d+):")
# A table BODY row in -layout text: at least one column gutter — a run of 3+ spaces between two glyphs.
# Centered/justified caption prose uses single internal spaces, so it never matches; any real multi-column
# row does. A caption with NO such line after it on the page has no table body there → it is orphaned.
_TABLE_ROW_RE = re.compile(r"\S {3,}\S")


def _pdf_orphan_caption_pages(pdf_path: pathlib.Path) -> list[tuple[int, str]]:
    """Caption-orphan sensor: a table caption stranded on a page while its table body flows to the next.
    Reads the -layout text per page; flags a page carrying a "Table N-N:" caption with NO table-row line
    after it on that page. Same shape as the orphaned-heading sensor — read the rendered PDF, assert a
    layout invariant. Returns (page_number, caption_label) per orphan."""
    layout = _run_pdftotext(pdf_path, "-layout", purpose="the caption-orphan sensor")
    orphans: list[tuple[int, str]] = []
    for pno, page in enumerate(layout.split("\x0c"), start=1):
        lines = page.splitlines()
        cap_idxs = [i for i, ln in enumerate(lines) if _TABLE_CAPTION_RE.match(ln)]
        # A page with many caption labels is the list-of-tables index, never a float body — skip it.
        if not cap_idxs or len(cap_idxs) > 4:
            continue
        for ci in cap_idxs:
            if not any(_TABLE_ROW_RE.search(ln) for ln in lines[ci + 1:]):
                orphans.append((pno, _TABLE_CAPTION_RE.match(lines[ci]).group(1)))
    return orphans


# ── Part-opener single-page sensor ────────────────────────────────────────────────────────────────────
# A numbered Part opens with a divider block — the "Part N" kicker over the big Part title — immediately
# The chapter title, one navigation map, question and Key Ideas form the opener.
# Introductory prose follows directly. Check the rendered apparatus together;
# no duplicated chapter heading or vocabulary-band marker is required.
def _pdf_part_opener_spread(pdf_path: pathlib.Path, part_titles: dict[int, str],
                            norm: "Callable[[str], str]",
                            facing_parity: bool) -> list[dict]:
    """Check that each chapter title, question and Key Ideas appear together.

    The navigation graphic is verified by figure assembly. Vocabulary bands and
    the repeated title before introductory prose were retired by the author.
    Optional facing parity is retained for callers requesting a print spread;
    the letter-sized reading edition does not impose it.
    """
    per_page = _pdf_per_page_text(pdf_path)
    q_label = norm(_PART_OPENER_QUESTION_LABEL).upper()
    apparatus = [q_label, norm(_PART_OPENER_IDEAS_LABEL).upper()]
    normed = [norm(t) for t in per_page]                 # title-case, for the divider-heading match
    normed_upper = [t.upper() for t in normed]           # for the uppercase apparatus-marker match
    results: list[dict] = []
    for part in sorted(p for p in part_titles if isinstance(p, int) and 0 < p < 9 and p not in (0, 9)):
        div = norm(f"Chapter {part}: {part_titles[part]}")  # divider heading, title-case ("Chapter N: Title" — renderer SSOT)
        # The verso carries the title heading AND the orientation apparatus; disambiguate on the apparatus so a
        # stray TOC/outline line echoing the heading is never mistaken for the orientation page.
        candidates = [i for i, t in enumerate(normed, 1)
                      if div in t and all(c in normed_upper[i - 1] for c in apparatus)]
        if not candidates:
            candidates = [i for i, t in enumerate(normed, 1) if div in t]  # fall back so (a) can still report
        opener = max(candidates, key=lambda i: len(normed[i - 1].split())) if candidates else None
        nxt = normed_upper[opener] if (opener is not None and opener < len(normed_upper)) else ""
        orientation_found = opener is not None
        carries_nav = bool(opener is not None
                           and all(c in normed_upper[opener - 1] for c in apparatus))
        fits_one_page = bool(opener is not None and not any(marker in nxt for marker in apparatus))
        facing_ok = True
        if facing_parity and opener is not None:
            facing_ok = (opener % 2 == 0) and ((opener + 1) % 2 == 1)
        ok = orientation_found and carries_nav and fits_one_page and facing_ok
        results.append({
            "part": part, "opener": opener, "ok": ok,
            "orientation_found": orientation_found, "carries_nav": carries_nav,
            "fits_one_page": fits_one_page, "facing_parity": facing_ok,
        })
    return results


# ── Overflow (margin-bleed) sensor ───────────────────────────────────────────────────────────────────
# The book's page geometry (set in the Typst preamble): US-Letter portrait (8.5×11in) with an ASYMMETRIC
# margin — a 0.875in binding margin + a 5.75in text measure (text box ends 6.625in from the left) + a
# 1.875in OUTER margin holding the Tufte note column (0.35in gutter · 1.3in note · 0.225in trim). The wide
# apparatus flips to landscape (11×8.5in, 0.6in x-margins, no note column). `pdftotext -bbox` reports word
# boxes in PDF points (72/in) with each page's width, so the edges below are derived from page width alone.
#
# The portrait body has TWO zones, because a margin note deliberately sits PAST the old text edge (it would
# false-fail a single-edge sensor). A word is a genuine bleed only if it ORIGINATES in its zone and crosses
# that zone's outer bound:
#   • text-overflow  — a word whose left starts in the text column (xMin < text_right) and whose right runs
#                       past the text edge (xMax > text_right + tol). Real content-into-margin overflow.
#   • margin-note bleed — a word that STARTS in the note column (xMin ≥ text_right) and runs off the physical
#                       page (xMax > page_w − outer_trim + tol). The structural backstop if the sidenote
#                       measure-gate ever lets a too-wide note into the margin.
# Landscape apparatus keeps the original single-edge check (page_w − 0.6in); it has no note column.
_PT_PER_IN = 72.0
_LANDSCAPE_PAGE_W_PT = 11.0 * _PT_PER_IN        # 792 — the flipped apparatus page
_BODY_TEXT_RIGHT_PT = 7.375 * _PT_PER_IN        # 531 — portrait text box right edge (1.125in + 6.25in)
_BODY_OUTER_TRIM_PT = 0.225 * _PT_PER_IN        # 16.2 — note column → physical page-edge trim
_LANDSCAPE_XMARGIN_PT = 0.6 * _PT_PER_IN        # 43.2 — landscape apparatus x-margin
# The narrow 4.75in text edge governs BODY-SIZE type (running text ~13pt + code). DISPLAY type — the cover
# title, the Part-divider headings — sits on a page with its OWN full-width CENTERED layout, so it legibly
# extends past the body edge; it is exempt from the body edge and held only to the physical page edge. A
# word taller than this is display type. (Body ~13pt, code ~14pt tall; the cover title ~37pt.)
_DISPLAY_TYPE_HEIGHT_PT = 24.0
# Justified text hangs a soft hyphen or trailing punctuation a hair past the measure — measured max across
# the whole book is 3.6pt. A too-wide table's cell text bleeds far further (10pt+). 6pt sits in the clean gap:
# above every legitimate microtypographic overhang, below any real overflow.
_MARGIN_BLEED_TOL_PT = 6.0
_BODY_TEXT_LEFT_PT = 1.125 * _PT_PER_IN         # 81 — portrait text box left edge (mirrors the right edge)
# Margin notes render at the 8.5pt note face (word boxes ≤ ~9.5pt tall — same signature the blank-page
# sensor uses to exclude note words). Anything TALLER sitting right of the text column is body-size text
# escaped past the measure, not a note.
_NOTE_FACE_MAX_H_PT = 9.5

_BBOX_PAGE_RE = re.compile(r'<page width="([\d.]+)" height="[\d.]+">(.*?)</page>', re.S)
_BBOX_WORD_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', re.S)


def _pdf_margin_bleed(pdf_path: pathlib.Path) -> list[tuple[int, str, float, float]]:
    """Overflow sensor: no reader text may bleed past its page's right bound. Runs poppler `pdftotext -bbox`
    for per-word boxes + page geometry, then applies a per-page predicate. On the portrait body it is
    TWO-ZONE (see the geometry block above): a word in the text column bleeding past the text edge, OR a
    margin note running off the physical page. On the landscape apparatus it keeps the original single-edge
    check. This is the 260804 table-overflow class made mechanical (a too-wide table pushes cell text into
    the margin), companion to the Typst `fit-table` auto-fit; and, since 260806, the structural backstop for
    the Tufte margin-note layout (a note that escapes the sidenote measure-gate). Returns (page_number,
    word_text, word_right_pt, edge_pt) per offending word."""
    stdout = _run_pdftotext(pdf_path, "-bbox", purpose="the overflow sensor")
    bleeds: list[tuple[int, str, float, float]] = []
    for pno, pm in enumerate(_BBOX_PAGE_RE.finditer(stdout), start=1):
        page_w = float(pm.group(1))
        is_landscape = abs(page_w - _LANDSCAPE_PAGE_W_PT) < 2
        for wm in _BBOX_WORD_RE.finditer(pm.group(2)):
            xmin, ymin, xmax, ymax = (float(wm.group(i)) for i in (1, 2, 3, 4))
            if is_landscape:
                # landscape apparatus — single-edge check (no note column)
                edge = page_w - _LANDSCAPE_XMARGIN_PT
            elif ymax - ymin > _DISPLAY_TYPE_HEIGHT_PT:
                # display type (cover / Part-divider title, own centered layout) — hold to the page edge only
                edge = page_w - _BODY_OUTER_TRIM_PT
            elif xmin < _BODY_TEXT_RIGHT_PT:
                # text-column word — flag if it crosses the (narrow) text edge
                edge = _BODY_TEXT_RIGHT_PT
            elif ymax - ymin <= _NOTE_FACE_MAX_H_PT:
                # margin-note word (note-face height, right of the text column) — exempt from the text
                # edge, but hold to the physical page edge
                edge = page_w - _BODY_OUTER_TRIM_PT
            else:
                # BODY-SIZED text right of the text column is NOT a margin note — it is escaped content
                # (an inset column or block pushed past the measure). Before 260909 such words
                # masqueraded as margin notes and were held only to the page edge — the gap that let an
                # inset column run into the right margin without failing the gate. Held to the text edge.
                edge = _BODY_TEXT_RIGHT_PT
            if xmax > edge + _MARGIN_BLEED_TOL_PT:
                text = html.unescape(wm.group(5)).strip()
                bleeds.append((pno, text, round(xmax, 1), round(edge, 1)))
        # LEFT-EDGE leg (260909): no reader text may start left of the text block on an ordinary portrait
        # body page. Part-divider / opener pages set their own wider display layout (small apparatus labels
        # at ~57pt), so a page carrying DISPLAY-height type is exempt from this leg, as are landscape pages.
        if not is_landscape:
            words = [(float(wm.group(1)), float(wm.group(2)), float(wm.group(3)), float(wm.group(4)),
                      html.unescape(wm.group(5)).strip()) for wm in _BBOX_WORD_RE.finditer(pm.group(2))]
            if not any((y1 - y0) > _DISPLAY_TYPE_HEIGHT_PT for _, y0, _, y1, _ in words):
                for x0, y0, x1, y1, text in words:
                    if x0 < _BODY_TEXT_LEFT_PT - _MARGIN_BLEED_TOL_PT:
                        bleeds.append((pno, text, round(x0, 1), round(_BODY_TEXT_LEFT_PT, 1)))
    return bleeds


_BODY_PAGE_H_PT = 11.0 * _PT_PER_IN            # 792 — us-letter portrait height
_BODY_BOTTOM_MARGIN_PT = 1.0 * _PT_PER_IN      # 72 — 1in bottom y-margin (matches #set page)
_BODY_SAFE_BOTTOM_PT = _BODY_PAGE_H_PT - _BODY_BOTTOM_MARGIN_PT   # 720 — a word's yMax must not cross this
_BOTTOM_BLEED_TOL_PT = 6.0                     # same clean-gap tolerance as the horizontal sensor
_PAGENUM_RE = re.compile(r"^(?:\d+|[ivxlcdm]+)$")


def _pdf_bottom_margin_bleed(pdf_path: pathlib.Path) -> list[tuple[int, str, float, float]]:
    """Bottom-margin overflow sensor: no reader text may bleed past a PORTRAIT page's safe text bottom
    into the reserved bottom margin (page-number / footer band). Vertical companion to _pdf_margin_bleed
    and the structural backstop for the Tufte sidenote position-aware gate — a margin note anchored low on
    the page can pass the height cap yet run its bottom off the text region. Portrait body pages only (the
    landscape apparatus carries no note column). Exempts the running page number. Returns
    (page_number, word_text, yMax_pt, safe_bottom_pt) per offending word."""
    stdout = _run_pdftotext(pdf_path, "-bbox", purpose="the bottom-margin overflow sensor")
    bleeds: list[tuple[int, str, float, float]] = []
    for pno, pm in enumerate(_BBOX_PAGE_RE.finditer(stdout), start=1):
        page_w = float(pm.group(1))
        if abs(page_w - _LANDSCAPE_PAGE_W_PT) < 2:
            continue  # landscape apparatus — no note column, separate geometry
        for wm in _BBOX_WORD_RE.finditer(pm.group(2)):
            xmin, ymin, xmax, ymax = (float(wm.group(i)) for i in (1, 2, 3, 4))
            if ymax <= _BODY_SAFE_BOTTOM_PT + _BOTTOM_BLEED_TOL_PT:
                continue
            text = html.unescape(wm.group(5)).strip()
            if _PAGENUM_RE.match(text) and ymin >= _BODY_SAFE_BOTTOM_PT:
                continue  # running page number legitimately sits in the bottom margin
            bleeds.append((pno, text, round(ymax, 1), round(_BODY_SAFE_BOTTOM_PT, 1)))
    return bleeds


def _density_report(pdf_path: pathlib.Path) -> tuple[int, list[str]]:
    """Compute + print the words-per-page density metric and gate on: over the FIRST N pages, at least
    _DENSITY_MIN_FRACTION exceed _DENSITY_WORDS_THRESHOLD words. Returns (rc, problems): rc is 0 if the
    fraction holds, 1 otherwise; problems appended to the caller's list."""
    problems: list[str] = []
    per_page = _pdf_per_page_word_counts(pdf_path)
    total_pages = len(per_page)
    total_words = sum(per_page)
    overall = (total_words / total_pages) if total_pages else 0
    substantive = sorted(c for c in per_page if c >= 100)
    median = substantive[len(substantive) // 2] if substantive else 0

    window = per_page[:_DENSITY_FIRST_N_PAGES]
    n = len(window)
    dense = sum(1 for c in window if c > _DENSITY_WORDS_THRESHOLD)
    frac = (dense / n) if n else 0.0
    need_pct = int(_DENSITY_MIN_FRACTION * 100)
    passed = frac >= _DENSITY_MIN_FRACTION

    print("PDF words-per-page density:")
    print(f"  total pages ............. {total_pages}")
    print(f"  total words ............. {total_words}")
    print(f"  overall w/pg ............ {overall:.0f}  (total/pages)")
    print(f"  median w/pg (substantive) {median}  ({len(substantive)} pages ≥ 100 words)")
    print(f"  density check: {dense}/{n} pages > {_DENSITY_WORDS_THRESHOLD} words "
          f"({frac * 100:.0f}%) — {'PASS' if passed else 'FAIL'} (need >={need_pct}%)")

    if not passed:
        problems.append(f"density check: only {dense}/{n} of first pages > {_DENSITY_WORDS_THRESHOLD} "
                        f"words ({frac * 100:.0f}%), need >={need_pct}% — too airy (below O'Reilly "
                        f"technical density)")
    return (1 if problems else 0), problems


def verify_pdf(pdf_path: pathlib.Path) -> int:
    """Content-integrity gate over the rendered PDF. Extracts the text and asserts the WHOLE book is
    present against the source of truth. Returns 0 if the PDF contains the entire book, 1 otherwise.
    Also reused by the CI step so a truncated/broken render fails the Pages build. Checks:
      1. page count within [_PDF_PAGE_FLOOR, _PDF_PAGE_CEILING] (no collapse, no runaway),
      2. cover title present,
      3. every chapter title AND every rendered Part title present (no dropped/truncated chapter),
      4. the TOC lists exactly the source chapter set (none missing, none extra),
      5. a distinctive tail from the LAST section present (render did not stop partway),
      6. words-per-page density: ≥80% of the first 100 pages exceed 400 words (O'Reilly-dense body)."""
    problems: list[str] = []

    sys.path.insert(0, str(ROOT / "tools"))
    from pdf_monochrome import assert_monochrome
    try:
        assert_monochrome(pdf_path)
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        problems.append(str(error))

    pages = _pdf_page_count(pdf_path)
    if pages < _PDF_PAGE_FLOOR:
        problems.append(f"page count {pages} < floor {_PDF_PAGE_FLOOR} (render collapsed/truncated)")
    if pages > _PDF_PAGE_CEILING:
        problems.append(f"page count {pages} > ceiling {_PDF_PAGE_CEILING} (runaway pagination)")

    text = _extract_pdf_text(pdf_path)

    # ASSERT (author-requested control): no RAW mermaid source may ship in the PDF. A rendered diagram
    # carries only its node labels as text; the `flowchart`/`subgraph`/`-->` syntax appears ONLY if a
    # ```mermaid fence shipped un-rendered as a code box (the exact bug this change fixes). Print an
    # explicit PASS/FAIL line so the control is visible in the build log.
    mermaid_hits = [m for m in MERMAID_SOURCE_MARKERS if m in text]
    if mermaid_hits:
        print(f"PDF MERMAID ASSERT: FAIL — raw mermaid source in PDF text: {mermaid_hits}", file=sys.stderr)
        problems.append(f"raw mermaid source shipped in PDF (markers: {mermaid_hits}) — "
                        "a ```mermaid fence rendered as source text, not a diagram")
    else:
        print("PDF MERMAID ASSERT: PASS — no raw mermaid source in PDF text.")

    # FOOTNOTE-MARKUP sensor (author-requested control): no RAW standard-markdown footnote marker may ship in
    # the PDF. Every `[^label]` reference must have rendered to a footnote (Deliverable 1) and every
    # `[^label]:` definition line must have been pulled out of the flow; a `[^label]` surviving in the
    # EXTRACTED text means a reference leaked un-rendered or a definition shipped as a body paragraph. The
    # scan pattern is the ref regex (a `[^label]:` definition leak also begins with `[^label]`, so both leak
    # shapes are caught). BLOCKING — the build renders every footnote, so this lands clean; a regression
    # (a new un-rendered footnote) refuses the CI deploy exactly like the mermaid/overflow sensors. The
    # intent: we can build the PDF ourselves, but the push-to-prod gate detects a footnote-render regression.
    footnote_leaks = sorted(set(_FOOTNOTE_REF_RE.findall(text)))
    if footnote_leaks:
        listing = ", ".join(f"[^{lbl}]" for lbl in footnote_leaks[:8])
        print(f"PDF FOOTNOTE-MARKUP SENSOR: FAIL — {len(footnote_leaks)} raw footnote marker(s) leaked into "
              f"rendered text: {listing}", file=sys.stderr)
        problems.append(f"raw footnote markup in PDF ({len(footnote_leaks)} distinct: {listing}) — a "
                        f"`[^label]` reference or `[^label]:` definition shipped un-rendered instead of a "
                        f"rendered footnote")
    else:
        print("PDF FOOTNOTE-MARKUP SENSOR: PASS — no raw footnote markup in PDF text.")

    # The cover sets the title as the tracked-caps EXPANSION line of the MAGE lockup (uppercased
    # glyphs), so the gate accepts either casing of the manifest title.
    if _BOOK_TITLE not in text and _BOOK_TITLE.upper() not in text:
        problems.append(f"cover title {_BOOK_TITLE!r} not found (cover did not render)")

    # The cover also sets the subtitle as a quiet serif-italic line (title case, not tracked caps), so
    # a silently-dropped subtitle block would ship undetected. Assert it in either casing when non-empty.
    if _BOOK_SUBTITLE and _BOOK_SUBTITLE not in text and _BOOK_SUBTITLE.upper() not in text:
        problems.append(f"cover subtitle {_BOOK_SUBTITLE!r} not found (subtitle block did not render)")

    # Source of truth: the discovered chapters + the projected appendix, in reading order. The PDF gate must
    # build the appendix in the SAME print projection the render used (`for_print=True`), so the expected
    # titles match what actually renders (e.g. Appendix E's dropped recipe page is not expected in the PDF).
    metrics = _load_metrics()
    chapters = _discover_chapters(metrics)
    appendix = build_appendix_chapters(next_part=max(c["part"] for c in chapters) + 1, for_print=True)
    backmatter = build_backmatter_chapters(next_part=max(c["part"] for c in (chapters + appendix)) + 1)
    full = chapters + appendix + backmatter

    # Normalize for matching so a markup / typographic difference cannot false-fail on intact content:
    #   - drop backtick markers: the typed IR renders a `code-span` in a title as PLAIN TEXT (no ` fences),
    #     so "Aggregate-compute protection (`lint-all` host mutex)" appears without the backticks;
    #   - fold typographic quotes/dashes to ASCII: the print renderer's smart-quotes turns a straight `'`
    #     into `’` (U+2019) and `--` into an en/em dash, so a title like "the runtime's events" or
    #     "read, don't hardcode" extracts with a curly apostrophe. The CONTENT matters, not the glyph.
    def _norm(s: str) -> str:
        s = s.replace("`", "")
        s = (s.replace("’", "'").replace("‘", "'")
               .replace("“", '"').replace("”", '"')
               .replace("–", "-").replace("—", "-").replace("‐", "-"))
        return re.sub(r"\s+", " ", s.strip())

    text_norm = _norm(text)

    def _present(s: str) -> bool:
        return _norm(s) in text_norm

    # The appendix chapter heading in the print edition renders the title WITHOUT its "Appendix X - N."
    # numeric prefix (the part-divider already names the family). Match on the title portion after that
    # prefix so a present-but-un-prefixed appendix heading is not falsely reported missing.
    _APPENDIX_PREFIX = re.compile(r"^Appendix\s+[A-Z]\s*[-—]\s*\d+\.\s*")

    def _title_present(title: str) -> bool:
        if _present(title):
            return True
        stripped = _APPENDIX_PREFIX.sub("", title)
        return stripped != title and _present(stripped)

    # Every chapter title must appear.
    missing_titles = [c["chapter_title"] for c in full if not _title_present(c["chapter_title"])]
    if missing_titles:
        problems.append(f"{len(missing_titles)} section title(s) missing from PDF: {missing_titles[:5]}")

    # Every rendered Part title: front matter (0) emits no divider; every other top-level group DOES —
    # the numbered Parts 1–8, the top-level Conclusion (9, matter), the appendix families, and the synthetic
    # back matter (matter). A matter part's divider text is its own `part_title` ("Conclusion" / "Back Matter").
    rendered_parts = sorted({c["part"] for c in full if c["part"] != 0})
    for p in rendered_parts:
        part_recs = [c for c in full if c["part"] == p]
        appendix_part = next((c for c in part_recs if c.get("is_appendix")), None)
        matter_part = next((c for c in part_recs if c.get("is_matter")), None)
        if appendix_part:
            pt = appendix_part["part_title"]
        elif matter_part:
            pt = matter_part["part_title"]
        else:
            pt = _PART_TITLES.get(p, "")
        if pt and not _present(pt):
            problems.append(f"Chapter title {pt!r} (top-level unit {p}) missing from PDF")

    # Tail: a distinctive word-run from the LAST section's rendered body must appear (not truncated).
    # Extract the run and search the PDF text through the SAME normalization (_norm), so the check does
    # not false-fail when the tail contains short words or spans a reflow line-break:
    #   - the token pattern keeps 1-char words ("a", "I") — a `+` quantifier dropped them, so a tail
    #     ending "...not a footnote to it" extracted as "not footnote to" and missed the real PDF text;
    #   - _norm() collapses all whitespace to single spaces (and straightens quotes) on BOTH the run and
    #     the searched text, so a run split across a line-break in the PDF still matches.
    # The guard's anti-truncation strength is preserved: a genuinely truncated render simply lacks the
    # last section's tail words in the extracted PDF text, so the substring check still fails — the
    # normalization only removes whitespace/short-word false-negatives, never manufactures a match.
    last = full[-1]
    tail_words = re.findall(r"[A-Za-z][A-Za-z'-]*", md_to_html(last["body_md"]))
    # take a 6-word run from near the end of the last section
    if len(tail_words) >= 12:
        tail_run = _norm(" ".join(tail_words[-8:-2]))
        if tail_run and tail_run not in text_norm:
            # fall back to a shorter run (rendering may split a hyphenated word)
            short = _norm(" ".join(tail_words[-6:-3]))
            if short not in text_norm:
                problems.append(f"tail run from last section {last['slug']!r} not found "
                                f"({short!r}) — render may be truncated")

    # Words-per-page density metric (prints its own report). Density is a house-style PREFERENCE,
    # not a correctness property — the 2nd-pass tightening deliberately thinned Parts I–II — so it is
    # AUDIT-ONLY per author call 260812: still computed + printed, but no longer gates the build.
    # (Do NOT lower _DENSITY_MIN_FRACTION; just stop appending to `problems`.)
    _, density_problems = _density_report(pdf_path)
    if density_problems:
        print(f"  density: AUDIT-ONLY (house-style, author call 260812) — "
              f"{len(density_problems)} advisory finding(s), NOT gating")

    # Orphaned-heading sensor: no page may carry ONLY a chapter/note title with its body flowing to the next
    # (the empty-page-with-only-a-title failure). BLOCKING — the keep-together title-fold in the Typst emitter
    # makes this impossible for notes, and this control catches any residual across the whole book.
    orphans = _pdf_orphan_heading_pages(pdf_path, [c["chapter_title"] for c in full], _norm)
    if orphans:
        listing = ", ".join(f"p{n} ({t!r})" for n, t in orphans[:8])
        print(f"PDF ORPHANED-HEADING SENSOR: FAIL — {len(orphans)} page(s) hold only a title: {listing}",
              file=sys.stderr)
        problems.append(f"orphaned heading(s): {len(orphans)} page(s) carry a title with the body on the "
                        f"next page — {listing}")
    else:
        print("PDF ORPHANED-HEADING SENSOR: PASS — no page holds only a title.")

    # Overflow (margin-bleed) sensor: no reader text may bleed past the page text box (the wide-table-overflow
    # class). BLOCKING — the Typst `fit-table` auto-fit scales a too-wide table down to the measure, and this
    # catches any residual bleed across the whole book.
    bleeds = _pdf_margin_bleed(pdf_path)
    if bleeds:
        listing = ", ".join(f"p{n} {t!r} (x{xm}>{ed})" for n, t, xm, ed in bleeds[:8])
        print(f"PDF OVERFLOW SENSOR: FAIL — {len(bleeds)} word(s) bleed past the text box: {listing}",
              file=sys.stderr)
        problems.append(f"content margin-bleed: {len(bleeds)} word(s) overflow the page text box — a table "
                        f"or block is too wide; route it to the landscape apparatus or restructure it "
                        f"({listing})")
    else:
        print("PDF OVERFLOW SENSOR: PASS — no content bleeds past the text box.")

    # Bottom-margin overflow sensor: no reader text may bleed past a portrait page's safe bottom into the
    # reserved bottom margin (page-number band). Catches the Tufte-sidenote VERTICAL-overflow class — a note
    # anchored low on the page that passes the height cap but runs its bottom off the text region. The
    # position-aware sidenote gate is the suspenders; this is the belt. AUDIT-ONLY-first: prints only, does
    # NOT contribute to the exit code, until the sidenote fix drains it to 0 — then promote to `problems`.
    vbleeds = _pdf_bottom_margin_bleed(pdf_path)
    if vbleeds:
        listing = ", ".join(f"p{n} {t!r} (y{ym}>{sb})" for n, t, ym, sb in vbleeds[:8])
        print(f"PDF BOTTOM-MARGIN SENSOR: AUDIT-ONLY FAIL — {len(vbleeds)} word(s) bleed into the bottom "
              f"margin: {listing}", file=sys.stderr)
        # AUDIT-ONLY (rule #55): not appended to `problems` until the sidenote fix lands clean, then promote.
    else:
        print("PDF BOTTOM-MARGIN SENSOR: PASS — no content bleeds into the bottom margin.")

    # Caption-orphan sensor: no table caption may sit stranded on a page while its table body flows to the
    # next. BLOCKING — the sticky-caption Typst show-rule keeps every caption with its body, and this control
    # catches any residual across the whole book. (Lands clean/green: the keep-together fix drives it to 0.)
    cap_orphans = _pdf_orphan_caption_pages(pdf_path)
    if cap_orphans:
        listing = ", ".join(f"p{n} ({lbl!r})" for n, lbl in cap_orphans[:8])
        print(f"PDF CAPTION-ORPHAN SENSOR: FAIL — {len(cap_orphans)} table caption(s) stranded from their "
              f"body: {listing}", file=sys.stderr)
        problems.append(f"caption orphan(s): {len(cap_orphans)} table caption(s) sit on a page with the "
                        f"table body on the next — {listing}")
    else:
        print("PDF CAPTION-ORPHAN SENSOR: PASS — every table caption rides with its body.")

    # Part-opener SPREAD sensor (round-7): each numbered Part opens on a two-page orientation spread (verso =
    # title + subway map + Part-local map + question + thesis box + nav strip; recto = intro prose). Four legs
    # per Part — orientation found, orientation fits one page, verso carries the nav apparatus, and (print only)
    # even/odd facing parity. BLOCKING (round-7 W3 promotion, rule #55 audit-only-first): landed AUDIT-ONLY,
    # bedded in clean across all six openers, now promoted to contribute to the exit code — a regressed opener
    # (missing orientation, an overflowing verso, a stripped nav apparatus) fails the build instead of only
    # printing.
    _facing = False  # The shared screen/print review edition uses open-any chapter starts.
    spread_results = _pdf_part_opener_spread(pdf_path, _PART_TITLES, _norm, _facing)
    spread_fails = [r for r in spread_results if not r["ok"]]
    for r in spread_results:
        op = r["opener"]
        where = f"p{op}" if op is not None else "not found"
        if r["ok"]:
            print(f"  Chapter {r['part']} spread: PASS — orientation verso {where}, nav apparatus present, "
                  f"fits one page{', facing parity OK' if _facing else ''}.")
        else:
            legs = [name for name in ("orientation_found", "carries_nav", "fits_one_page", "facing_parity")
                    if not r[name] and (name != "facing_parity" or _facing)]
            print(f"  Chapter {r['part']} spread: FAIL — verso {where}; failing leg(s): {', '.join(legs)}.",
                  file=sys.stderr)
    if spread_fails:
        listing = ", ".join(f"Chapter {r['part']}" for r in spread_fails)
        print(f"PDF CHAPTER-OPENER SPREAD SENSOR: BLOCKING FAIL — {len(spread_fails)} chapter opener spread(s) "
              f"not clean: {listing}.", file=sys.stderr)
        problems.append(f"chapter-opener spread(s) not clean: {len(spread_fails)} — {listing}")
    else:
        print(f"PDF CHAPTER-OPENER SPREAD SENSOR: BLOCKING PASS — all {len(spread_results)} chapter opener spreads clean"
              f"{' (incl. facing parity)' if _facing else ''}.")

    # Detailed contents span the pages between Acknowledgments and the Author's Note.
    toc_pages = [_norm(page) for page in _pdf_per_page_text(pdf_path)]
    note = next((i for i, page in enumerate(toc_pages) if page.startswith("Author's Note")), None)
    if len(toc_pages) < 4 or not toc_pages[1].startswith("Acknowledgments") or not toc_pages[2].startswith("Contents") or note is None:
        problems.append("Front matter must open with the title, Acknowledgments, Contents, and Author's Note")
    else:
        contents = " ".join(toc_pages[2:note])
        for record in full:
            title = _norm(record["chapter_title"])
            if title not in contents and not record.get("is_part_page"):
                problems.append(f"Missing Contents entry for {title!r}")
        if "Bibliography" not in contents:
            problems.append("Contents is missing its Bibliography entry")

    # Native insets occupy the full text measure in normal flow. Preserve inset
    # presence and the one-authored-opening-per-page rule; margin and blank
    # page sensors hold overflow and whitespace. A right-float outside strip no
    # longer exists in this layout, so measuring it would be a vacuous pass.
    import check_native_insets
    inset_findings = check_native_insets.check(pdf_path)
    if inset_findings:
        problems.extend("native inset: " + finding for finding in inset_findings)
    else:
        print("PDF NATIVE-INSET SENSOR: PASS — all titles present; at most one authored opening per page.")

    # BLANK-PAGE RATCHET: no page may be left mostly blank by a NEW pagination failure (a forced break
    # abandoning a page, or an unbreakable downstream object dragging its whole block over). The sensor
    # (book/check_blank_pages.py) still flags a standing residue of known blanks — the committed baseline
    # `book/blank-page-baseline.json` records their fingerprints (keyed by the NEXT page's opening text,
    # not the page number, so content drift does not churn it) — so the gate BLOCKS only on a REGRESSION:
    # a flagged page whose fingerprint is not in the baseline. Drain the baseline as the remaining causes
    # are fixed (re-record via --write-baseline); the plain invocation stays the human diagnostic.
    # BLOCKING. Same pillow/numpy + poppler posture as the inset-wrap sensor above.
    try:
        import check_blank_pages as _cbp
        _bp_res = _cbp.ratchet(str(pdf_path))
    except ImportError as _e:
        print(f"PDF BLANK-PAGE RATCHET: BLOCKING FAIL — sensor unavailable ({_e}); the --pdf gate needs "
              f"pillow + numpy (book/requirements-pdf.txt). Install them to run this gate.", file=sys.stderr)
        problems.append("blank-page ratchet unavailable — pillow/numpy not installed (book/requirements-pdf.txt)")
    else:
        if _bp_res is None:
            print(f"PDF BLANK-PAGE RATCHET: BLOCKING FAIL — baseline missing ({_cbp.BASELINE_PATH}); "
                  f"record it: python3 book/check_blank_pages.py {pdf_path} --write-baseline", file=sys.stderr)
            problems.append("blank-page ratchet baseline missing (book/blank-page-baseline.json)")
        else:
            _bp_new, _bp_resolved = _bp_res
            if _bp_new:
                listing = ", ".join(f"p{f['page']} ({f['blank_frac']:.0%} blank, next: "
                                    f"{f['next_page_starts'][:40]!r})" for f in _bp_new[:6])
                print(f"PDF BLANK-PAGE RATCHET: BLOCKING FAIL — {len(_bp_new)} NEW mostly-blank page(s) "
                      f"beyond the baseline: {listing}.", file=sys.stderr)
                problems.append(f"blank-page ratchet: {len(_bp_new)} new mostly-blank page(s) — {listing}")
            else:
                print(f"PDF BLANK-PAGE RATCHET: BLOCKING PASS — no new mostly-blank page beyond the "
                      f"baseline ({len(_cbp.load_baseline() or [])} standing, {len(_bp_resolved)} resolved).")

    if problems:
        print(f"PDF CONTENT-INTEGRITY FAILURES ({len(problems)}):", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print(f"PDF content-integrity OK: {pages} pages, title present, "
          f"{len(full)} chapter titles + {len(rendered_parts)} part titles present, tail present.")
    return 0


def assert_pdf_size(pdf_path: pathlib.Path) -> None:
    """Shipped-size gate. Fails loud (raises SystemExit) if the FINAL PDF exceeds `_PDF_MAX_BYTES` (8 MiB).

    Call this AFTER the qpdf repack so the number checked is the post-repack size that actually ships. A
    bloated PDF is almost always a full-bleed cover or an un-downsampled image rasterized at print DPI —
    a dense whole-book render is ~4.3 MB, so 8 MiB leaves generous headroom while still catching a 30 MB
    regression. Prints a PASS line when green so the control is visible in the build log alongside the
    content-integrity gate."""
    size = pdf_path.stat().st_size
    if size > _PDF_MAX_BYTES:
        raise SystemExit(
            f"PDF SIZE GATE: FAIL — {pdf_path.name} is {size / 1_048_576:.1f} MB "
            f"({size:,} bytes), over the {_PDF_MAX_BYTES / 1_048_576:.0f} MB "
            f"({_PDF_MAX_BYTES:,} bytes) ceiling.\n"
            "  Hint: a filter-heavy full-bleed cover rasterizes huge — pre-rasterize it to a compressed "
            "image (or downsample any oversized image) before shipping.")
    print(f"PDF SIZE GATE: PASS — {size / 1_048_576:.1f} MB "
          f"<= {_PDF_MAX_BYTES / 1_048_576:.0f} MB ceiling.")


def _pdf_is_tagged(pdf_path: pathlib.Path) -> bool:
    """Return True if the PDF is tagged (has a struct tree root).

    Strategy: use `pdfinfo` (poppler) which reports "Tagged: yes" in its output — reliable even after
    qpdf object-stream compression (which packs /StructTreeRoot inside a compressed xref stream so a raw
    byte scan would miss it). Falls back to a byte scan on the raw un-compressed input PDF only.
    `pdfinfo` is always on PATH when the build runs (it is installed for the content-integrity gate)."""
    import subprocess
    import shutil
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        r = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True)
        if r.returncode == 0:
            return "Tagged:          yes" in r.stdout or "Tagged: yes" in r.stdout
    # pdfinfo absent — fall back to raw byte scan (works for non-object-stream PDFs only).
    data = pdf_path.read_bytes()
    return b"/StructTreeRoot" in data


def _book_last_modified() -> str:
    """The book's last content-modification date (YYYY-MM-DD) for the print cover footer. Prefers the last
    git commit that touched `book/` (the real content change, stable across rebuilds of the same source);
    falls back to today's date when git is unavailable (a shallow export, a non-git checkout)."""
    import subprocess
    import datetime
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cd", "--date=short", "--", "book"],
                           cwd=str(ROOT), capture_output=True, text=True)
    except OSError:
        r = None  # git binary absent — fall through to the build-date fallback below
    if r is not None and r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return datetime.date.today().isoformat()


def _typst_repro_env(last_modified: str) -> "dict[str, str]":
    """Environment for `typst compile` with a PINNED creation timestamp (SOURCE_DATE_EPOCH, the
    reproducible-builds convention Typst honors): two clean builds of the same source yield
    byte-identical PDFs. Without it Typst stamps wall-clock CreationDate/ModDate SECONDS into the
    document metadata — the only bytes that differed between back-to-back builds (measured 260909;
    the layout itself is deterministic). Pinned to midnight UTC of the last content-commit date,
    the same date the cover footer prints."""
    import datetime
    d = datetime.date.fromisoformat(last_modified)
    epoch = int(datetime.datetime(d.year, d.month, d.day, tzinfo=datetime.timezone.utc).timestamp())
    env = dict(os.environ)
    env["SOURCE_DATE_EPOCH"] = str(epoch)
    return env


def _emit_book_staple(doc) -> None:
    """Emit book/dist/mage-book-stapled.md — the WHOLE book (front matter → parts → back matter →
    appendices) as one markdown file, walked from the SAME typed IR `Document` the Typst/PDF
    projection renders, in the same chapter order — so the staple cannot drift from the built book.
    Each chapter's raw source blocks print under a header naming its part + title + slug.

    A LOCAL review aid for reading the book as one scroll. Gitignored (book/dist/ whole) and
    skipped in CI, so it can never reach the published Pages artifact."""
    if os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS"):
        print("staple: skipped (CI build — local review aid only)")
        return
    out_dir = HERE / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "mage-book-stapled.md"
    rule = "=" * 64
    sections: list[str] = []
    for c in doc.chapters:
        part_label = c.part_title.strip() if c.part_title.strip() else f"Chapter {c.part}"
        prefix = c.fig_prefix or f"{c.part}.{c.chapter}"
        # Appendix titles already lead with their own locator ("A.1 Model Coherence") — don't repeat it.
        already = c.title.startswith(prefix) or c.title.startswith(f"Appendix {prefix}")
        number = "" if c.is_matter or already else f"{prefix} — "
        body = "\n\n".join(b.raw for b in c.blocks).strip()
        sections.append("\n".join([
            rule,
            f"# {part_label} · {number}{c.title}",
            f"<!-- chapter: {c.slug} -->",
            rule,
            "",
            body,
        ]))
    preamble = "\n".join([
        "<!-- GENERATED by book/build_book.py — local review aid; do not edit. -->",
        f"# {_BOOK_MANIFEST['title']} — stapled review copy",
        "",
        "The full book as one markdown scroll — front matter, every part and chapter, back matter,",
        "and appendices — walked from the same typed book IR the PDF build renders, in the same",
        "reading order. Emitted by the LOCAL `--pdf` build only: gitignored, skipped in CI, never",
        "published. Each chapter prints under a header naming its part, number, title, and slug.",
    ])
    out.write_text(preamble + "\n\n" + "\n\n\n".join(sections) + "\n", encoding="utf-8")
    print(f"staple → {out.relative_to(ROOT)} ({len(doc.chapters)} chapters)")


def _expected_chapter_headings(source: str) -> int:
    """Chapter headings the compiled PDF will actually carry as tagged H1s.

    `\\chapter*{\\bibname}` appears in `\\renewcommand{\\bibsection}{...}` — a macro DEFINITION, not
    an invocation — so counting every `\\chapter*{` occurrence inflates the expectation by one and
    expects a heading that need not exist: the bibliography prints nothing in a section that cites
    nothing. Measured 261028 across the section PDFs: appendices E, G and I carry 0 Reference
    structures and 2 H1s against a counted 3 (refused); appendix J carries 16 References and 3 H1s
    against the same counted 3 (passed, and only because its bibliography rendered). Excluding the
    definition keeps the bound DERIVED per section — every real chapter must still be tagged — rather
    than relaxing it to a constant that would stop noticing an untagged chapter.
    """
    return (len(re.findall(r"\\chapter\*?\{", source))
            - len(re.findall(r"\\chapter\*?\{\\bibname\}", source)))


def build_pdf() -> int:
    """Compile the native LaTeX whole book, then run the production PDF gates."""
    import book_ir
    sys.path.insert(0, str(ROOT / "tools"))
    import mage_latex
    from pdf_structure import check_pdf, check_numbered_bookmarks
    from pdf_optimize import deduplicate_pdf

    _emit_writing_style_export()
    try:
        pdf_out = mage_latex.build_pdf()
        # Paired artwork can repeat identical font/vector resources. Merge those
        # objects without rasterizing figures or altering their printed content.
        deduplicate_pdf(pdf_out)
        # Lossless object-stream packing retains vector artwork and the tag tree.
        packed = pdf_out.with_suffix('.packed.pdf')
        qpdf_repack(pdf_out, packed)
        doc = book_ir.parse_book(include_appendices=True, for_print=True)
        _emit_book_staple(doc)
        driver = ROOT / "book/latex/build/mage-book.tex"
        driver_text, chapters, _ = mage_latex.pdf_sources(driver)
        source = driver_text + "\n" + "\n".join(chapters)
        from mage_inset_print import count_print_figures
        check_pdf(pdf_out, single_page_tables=True, headings=_expected_chapter_headings(source),
                  sections=len(re.findall(r"\\section\*?\{", source)),
                  tables=source.count(r"\begin{longtable}") + source.count(r"\begin{table}") + source.count(r"\captionof{table}"),
                  figures=count_print_figures(source))
        check_numbered_bookmarks(pdf_out, book_ir.book_records(include_appendices=True, for_print=True))
        import mage_tikz_links
        figure_manifest = json.loads((driver.parent / 'grayscale-figures.json').read_text())
        mage_tikz_links.verify_book(pdf_out, driver.with_suffix('.aux'), figure_manifest,
                                    anchor_prefix='tikz-figure:')
        assert_pdf_size(pdf_out)
        return verify_pdf(pdf_out)
    except (RuntimeError, ValueError, OSError) as error:
        print(f"ERROR: native LaTeX PDF build failed: {error}", file=sys.stderr)
        return 1


# ─────────────────────── Per-section split PDFs (review aid; additive to `--pdf`) ────────────────────────
# A `--pdf` run also emits one PDF per logical book section, so the author can open just the front
# matter, one chapter, the back matter, or the appendices. These gitignored artifacts pass native
# compilation and PDF structure checks (including expected headings), rather than the full edition's
# page-count and part-opener checks.
#
# They are declared LOCAL-ONLY in book-manifest.json: built locally and at pre-push, never in CI and
# never published. `_pdf_split_enabled` derives that from the declaration rather than restating it, so
# this build behaves the same way wherever it runs from. An explicit `--no-split` is the manual
# full-edition-only escape. The manifest states what the local-only scope costs in gate coverage.

#: The exact section filenames the reviewer asked for (`mage-book-<Section>.pdf`).
def _pdf_split_sections(doc: "object") -> "list[tuple[str, list[str]]]":
    """The ONE canonical grouping of the book's ordered chapters into the review sections, keyed off the
    same `part` field the whole-book render iterates:
      part 0 → FrontMatter · parts 1-8 → Chapter1…Chapter8 · part 9 → Conclusion · parts ≥ 10 → Appendices
    (the appendices front-door divider plus every appendix chapter) · the synthetic matter tail → BackMatter.
    It reuses the IR chapter order, so each
    section is a contiguous slice of the whole-book reading order — there is no second section model that
    could drift from the full projection.

    ADDITIVELY, each individual lettered appendix part (every distinct `part ≥ 8` that carries an appendix
    letter — A, B, C, …) ALSO becomes its own section, `Appendix<letter>`, appended AFTER the combined
    `Appendices` entry. The combined `Appendices` PDF stays unchanged; the per-appendix PDFs are extra review
    aids. The appendix letter is derived from the appendix's front-door chapter, whose `fig_prefix` is the
    bare single letter (`A`, `B`, …) — the same lettering the web build stamps; a part with no letter (the
    umbrella `Appendices` front-door divider) rides the combined PDF only and gets no per-appendix entry.
    Both the combined and per-appendix sections project through the SAME split path, so no second model
    drifts. Returns ordered `(filename-suffix, [slug, …])` pairs."""
    def _bucket(ch: "object") -> str:
        part = ch.part  # type: ignore[attr-defined]
        if part == 0:
            return "FrontMatter"
        if 1 <= part <= 8:
            return f"Chapter{part}"
        if part == 9:
            return "Conclusion"   # the top-level Conclusion (matter part 9)
        if getattr(ch, "is_matter", False):
            return "BackMatter"   # the synthetic post-appendix apparatus (Colophon, About-the-Author)
        return "Appendices"

    buckets: "dict[str, list[str]]" = {}
    order: "list[str]" = []
    appendix_slugs: "dict[int, list[str]]" = {}   # appendix part-number → its chapter slugs
    appendix_order: "list[int]" = []              # appendix part-numbers in reading order
    appendix_letter: "dict[int, str]" = {}        # appendix part-number → its bare letter (A, B, …)
    for ch in doc.chapters:  # type: ignore[attr-defined]
        key = _bucket(ch)
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        buckets[key].append(ch.slug)
        # The per-appendix split (below) keys off the appendix parts ≥ 9; the synthetic back matter also sits
        # above the appendices but is NOT an appendix — exclude it so it never mints a bogus per-appendix PDF.
        if ch.part >= 9 and not getattr(ch, "is_matter", False):
            if ch.part not in appendix_slugs:
                appendix_slugs[ch.part] = []
                appendix_order.append(ch.part)
            appendix_slugs[ch.part].append(ch.slug)
            # The appendix front-door chapter carries the bare letter as its float-numbering prefix
            # ("A", "B", …); subordinate chapters carry "A.1"/"B.24"/… A part with no bare-letter chapter
            # (the umbrella "Appendices" front-door divider) yields no per-appendix section.
            fp = getattr(ch, "fig_prefix", None)
            if fp and re.fullmatch(r"[A-Z]", fp):
                appendix_letter[ch.part] = fp

    sections: "list[tuple[str, list[str]]]" = [(k, buckets[k]) for k in order]
    for part in appendix_order:
        letter = appendix_letter.get(part)
        if not letter:
            continue  # the umbrella Appendices front-door divider — no standalone per-appendix PDF
        sections.append((f"Appendix{letter}", appendix_slugs[part]))
    return sections


# The artifact-scope vocabulary, the content cache key, the stamp guard, the per-worker LuaLaTeX
# cache and the pool's worker count all live in `tools/latex_reuse.py`, because the handbook's
# per-chapter review PDFs are the same problem wearing another name. The wrappers below keep this
# module's local names and add what is specific to the BOOK's sections; the mechanism is shared, so a
# fix to the stamp semantics reaches both books at once.
sys.path.insert(0, str(ROOT / "tools"))
import latex_reuse  # noqa: E402  (ROOT is resolved above; `tools/` is a flat script directory)


def _split_jobs() -> int:
    """Worker count for the section compiles — `MAGE_PDF_SPLIT_JOBS`, default 4, clamped to 1..6.

    The measurement that sets the default (261106, interleaved settings, read on achieved overlap
    rather than confounded wall-clock) is recorded at `latex_reuse.pool_workers`. Raw data:
    `.scratch/compile-sweep-261106*.jsonl`; readout `.scratch/prepush-pool-measured-261106.md`.
    """
    return latex_reuse.pool_workers("MAGE_PDF_SPLIT_JOBS")


def _split_texmf_cache(worker: int) -> pathlib.Path:
    """This book's per-worker LuaLaTeX cache. See `latex_reuse.worker_texmf_cache` for the hazard."""
    return latex_reuse.worker_texmf_cache("split", worker)


# Everything OUTSIDE a section's own driver and chapters that can still change its PDF. Hashed into
# the cache key below, so an edit to the house style or the structure checker recompiles every section
# rather than silently reusing a PDF the new rules were never applied to. Kept as an explicit tuple
# because the alternative — a glob over `latex/` — would quietly stop covering a file that moved.
_SECTION_KEY_INPUTS = (
    "latex/house.sty",            # the shared class both books compile against
    "latex/book-fonts.tex",       # font selection: changes metrics, hence pagination
    "book/latex/mageplainnat.bst",  # bibliography style
    "book/book-manifest.json",    # title/author/subtitle, rendered onto the cover page
    "tools/latex_build.py",       # the pass loop AND the diagnostics allow-list — a gate input
    "tools/latex_reuse.py",       # the cache key and the stamp guard themselves
    "tools/pdf_structure.py",     # check_pdf: the per-section structure gate itself
    "tools/pdf_monochrome.py",    # rendered interior-color gate
    "tools/mage_tikz_links.py",   # native-figure link geometry and destination gate
)

#: Namespaces this book's keys from the handbook's. Changing it invalidates every section stamp once,
#: which is the correct response to a change in what the key MEANS.
_SECTION_CACHE_VERSION = "section-pdf-cache-v1"


def _section_cache_key(driver_text: str, chapter_texts: "list[str]", bibliography: str,
                       assets: "list[str]") -> str:
    """Digest every input a section's PDF is derived from — contents, never mtimes.

    The channels: the driver, the chapters it `\\input`s, the bibliography projection, every graphic
    the chapters include (the figure pool is content-addressed by filename, but hashing the bytes also
    catches a corrupted or hand-replaced pool), the shared inputs above, and the engine's identity.
    `latex_reuse.cache_key` holds the digest construction and the argument against an mtime key.
    """
    return latex_reuse.cache_key(_SECTION_CACHE_VERSION, shared_inputs=_SECTION_KEY_INPUTS,
                                 asset_inputs=assets,
                                 texts=[driver_text, *chapter_texts, bibliography])


def _section_is_current(stamp: pathlib.Path, key: str, destination: pathlib.Path) -> bool:
    """True only when THIS PDF, byte for byte, is the one that passed its checks on THESE inputs.

    `latex_reuse.is_current` holds the three conditions and why a reuse re-digests the published PDF
    rather than trusting the stamp. `MAGE_PDF_SPLIT_FORCE=1` ignores stamps entirely.
    """
    return latex_reuse.is_current(stamp, key, destination,
                                  force=latex_reuse.force_requested("MAGE_PDF_SPLIT_FORCE"))


def build_pdf_split() -> int:
    """Compile each review section through the same native LaTeX assembly, several at a time.

    The sections are mutually independent documents — each gets its own driver, its own output
    directory under `book/latex/build/<name>/`, and its own output PDF — so they are the one genuinely
    parallel part of the print build. Measured 261106: twenty-one sections compiled serially were the
    larger half of a book-PDF phase that ran over twenty minutes while the pre-push hook's three-worker
    pool sat one-third used, because the dominant phase was internally a chain of sequential LuaLaTeX
    invocations. There is no `-j` for ONE LaTeX document; there is for twenty-one of them.

    What is NOT parallel, and why: driver PREPARATION stays serial. `prepare_pdf` reads the whole-book
    `book_ir` record set and the full build's generated chapter `.tex`, and it would race that shared
    assembly if fanned out. On a quiet host it is also cheap (3-7s a section); under fleet load it is
    NOT — measured 261106 at load 80-150, the serial prepare of 21 sections ran past twenty minutes on
    its own, which the pool cannot touch. See `.scratch/prepush-pool-measured-261106.md`.

    CHANGE-AWARE: a section whose inputs are byte-identical to the last run that PASSED reuses its PDF
    instead of recompiling. That is the object-file model, and the section is already the right unit for
    it — each one is a separate document with its own driver and output, so no `\\includeonly` surgery is
    needed to get per-section granularity. `_section_cache_key` hashes every input; the stamp is written
    only after the gate passes; `MAGE_PDF_SPLIT_FORCE=1` recompiles everything. The author's common case
    — edit one chapter, refresh the review PDFs — then pays one compile rather than twenty-one.

    Same commands, same checks, same failure texts as the serial loop. Each section's output is buffered
    and printed in SECTION ORDER rather than completion order, so the log reads identically to the serial
    build; this repo has repeatedly lost a verdict to reading the wrong fragment of an interleaved log.
    """
    import book_ir
    sys.path.insert(0, str(ROOT / "tools"))
    import mage_latex
    import mage_tikz_review
    import mage_tikz_links
    from latex_build import compile_tex
    from pdf_structure import check_pdf, check_numbered_bookmarks

    import mage_assets

    doc = book_ir.parse_book(include_appendices=True, for_print=True)
    sections = _pdf_split_sections(doc)
    bookmark_records = book_ir.book_records(include_appendices=True, for_print=True)
    bookmark_slugs = dict(sections)
    try:
        figure_pool, figure_manifest = mage_tikz_review.compile_candidates()
    except (RuntimeError, ValueError, OSError) as error:
        print(f"ERROR: section PDF artwork: {error}", file=sys.stderr)
        return 1
    base = pathlib.Path(_PDF_FILENAME).stem
    # Prune ORPHANS only — a PDF whose section no longer exists under that index and name. The loop
    # here used to delete every section PDF up front, which would destroy the very artifact the cache
    # exists to reuse (and leaves the author with nothing on disk if a later section fails).
    expected = {f"{base}-{index:02d}-{suffix}.pdf" for index, (suffix, _) in enumerate(sections)}
    for old in HERE.glob(f"{base}-[0-9][0-9]-*.pdf"):
        if old.name not in expected:
            old.unlink()

    failures = []
    prepared = []
    for index, (suffix, slugs) in enumerate(sections):
        if not slugs:
            failures.append(suffix)
            continue
        name = f"{base}-{index:02d}-{suffix}"
        try:
            driver = mage_latex.prepare_pdf(slugs=slugs, name=name)
            active_figures = mage_tikz_review.publication_figures(
                driver, figure_pool, figure_manifest, excerpt=True)
            prepared.append((suffix, name, driver, active_figures))
        except (RuntimeError, ValueError, OSError) as error:
            print(f"ERROR: section {suffix}: {error}", file=sys.stderr)
            failures.append(suffix)

    jobs = _split_jobs()
    # Per-THREAD, not per-task — see `latex_reuse.thread_cache_claimer` for the race this avoids.
    _my_cache = latex_reuse.thread_cache_claimer("split")

    reused = []

    def compile_section(task):
        from pdf_monochrome import assert_monochrome
        suffix, name, driver, active_figures = task
        try:
            driver_text, chapter_texts, bibliography = mage_latex.pdf_sources(driver)
            source = driver_text + "\n" + "\n".join(chapter_texts)
            assets = sorted({asset for text in chapter_texts
                             for _, _, _, asset in mage_assets.graphics(text)})
            key = _section_cache_key(driver_text, chapter_texts, bibliography, assets)
            destination = HERE / (name + ".pdf")
            stamp = driver.with_suffix(".cache.json")
            if _section_is_current(stamp, key, destination):
                assert_monochrome(destination)
                check_numbered_bookmarks(destination, bookmark_records, bookmark_slugs[suffix])
                reused.append(suffix)
                return suffix, (f"Section PDF: {destination.name} "
                                f"({_pdf_page_count(destination)} pages) — reused, inputs unchanged"), None
            pdf = compile_tex(driver, texmf_cache=_my_cache())
            check_pdf(pdf, single_page_tables=True, headings=_expected_chapter_headings(source),
                      sections=len(re.findall(r"\\section\*?\{", source)))
            check_numbered_bookmarks(pdf, bookmark_records, bookmark_slugs[suffix])
            mage_tikz_links.verify_book(pdf, driver.with_suffix('.aux'), active_figures,
                                        anchor_prefix='tikz-figure:')
            assert_monochrome(pdf)
            shutil.copy2(pdf, destination)
            pages = _pdf_page_count(destination)  # one `pdfinfo` per section, not two
            # Stamped only now — after the compile converged, the diagnostics allow-list passed, and
            # the structure gate passed. The stamp therefore asserts "this exact PDF passed on these
            # exact inputs", which is the claim a later reuse relies on.
            #
            # The record comes from `latex_reuse.stamp_payload`, never hand-written, because the
            # guard that reads it back is `latex_reuse.is_current` — one function must own both
            # spellings or a renamed field reads as a permanent cache miss rather than as an error.
            # `pages` rides alongside as this caller's own annotation: the guard compares the
            # payload's own fields and ignores any others, so a field no reuse decision depends on
            # belongs here rather than in the shared record.
            stamp.write_text(json.dumps({**latex_reuse.stamp_payload(key, destination),
                                         "pages": pages}, indent=2) + "\n",
                             encoding="utf-8")
            return suffix, f"Section PDF: {destination.name} ({pages} pages)", None
        except (RuntimeError, ValueError, OSError) as error:
            return suffix, None, f"ERROR: section {suffix}: {error}"

    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        for suffix, line, error in pool.map(compile_section, prepared):
            if error:
                print(error, file=sys.stderr)
                failures.append(suffix)
            else:
                print(line)
    print(f"Native section PDFs: {len(sections) - len(failures)}/{len(sections)} passed "
          f"({len(prepared) - len(reused)} compiled, {len(reused)} reused; {jobs} worker(s))")
    return 1 if failures else 0


def _artifact_is_local_only(artifact_id: str) -> bool:
    """Whether book-manifest.json declares this build artifact local-only — review-only, never published.

    The `published` / `local-only` vocabulary is CLOSED and shared with the handbook; `latex_reuse`
    owns it and rejects any other scope rather than reading it as "not local-only" and publishing.
    """
    return latex_reuse.is_local_only(_BUILD_ARTIFACTS, artifact_id)


def _is_publication_run(env: "dict[str, str] | None" = None) -> bool:
    """Whether this build feeds the published site. See `latex_reuse.is_publication_run` for why the
    signal is the ENVIRONMENT rather than a flag in the workflow."""
    return latex_reuse.is_publication_run(env)


def _configure_pdf_rebuild(args: "list[str]") -> None:
    """An explicit all-edition rebuild must compile even unchanged review PDFs."""
    if "--rebuild-all" not in args:
        return
    if "--no-split" in args:
        raise ValueError("--rebuild-all cannot be combined with --no-split")
    os.environ["MAGE_PDF_SPLIT_FORCE"] = "1"


def _pdf_split_enabled(args: "list[str]", env: "dict[str, str] | None" = None) -> bool:
    """Whether a `--pdf` run also emits the per-section review PDFs.

    DERIVED from the artifact scope declared in book-manifest.json, so the decision lives in one
    place: a local-only artifact is skipped on a publication run and built everywhere else. The
    pre-push hook and the Pages workflow therefore run the identical `--pdf` command and cannot
    disagree about what it produces. `--no-split` stays the manual full-edition-only escape for a
    local caller that wants the shipped editions alone. An explicit `--rebuild-all` includes
    every review edition even in a publication environment, without changing upload scope.
    """
    if "--rebuild-all" in args:
        return True
    if "--no-split" in args:
        return False
    return not (_artifact_is_local_only("section-pdfs") and _is_publication_run(env))


def _emit_writing_style_export() -> None:
    """Regenerate the self-communicate skill's generated views from its manifest.json: the per-leg
    AGENTS.md routers (committed, drift-gated) and the mage-*-style.md distribution exports (gitignored,
    like book/mage-book.pdf). Both are derived, never hand-maintained; the manifest structural test fails
    on any drift. The exports are kept out of the chapter hierarchy by name (no `N.M-` prefix)."""
    import build_writing_style
    for out in build_writing_style.build_all():
        print(f"style export: {out.name} ({out.stat().st_size:,} bytes)")
    # Regenerate the AGENTS.md routers from the skill manifest (a view over manifest.json).
    import importlib.util
    skill_root = ROOT / "plugin" / "mage" / "skills" / "self-communicate"
    spec = importlib.util.spec_from_file_location("_sc_manifest", skill_root / "manifest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for p in mod.build_routers():
        print(f"router: {p.relative_to(skill_root)}")


def build_pages() -> "tuple[list[dict], list[dict]]":
    """The web build: run every content pass over the discovered chapters and assemble each page's
    BODY — the typed page records the MkDocs emitter (`book/book_mkdocs.py`) projects into the served
    web edition. Returns `(chapters, extras)`:

      - `chapters` — the ordered reading-order records (chapters + appendix + back matter + the List
        of Figures), each gaining `page_title` / `main_cls` / `main` (the rendered body: header +
        content + sequence bar + foot) / `head_meta` (the Scholar citation_* tags).
      - `extras` — the four generated pages (the landing `index`, the term index, the figures
        gallery, the bibliography) as the same record shape plus `nav_title`.

    The hand-rolled HTML shell (page()/toc_html chrome) retired at the C3 publish swap — this
    function writes NO files; the emitter owns the output tree. Fails loud (SystemExit) on an
    empty chapter discovery."""
    _emit_writing_style_export()
    metrics = _load_metrics()
    _load_citations()  # the committed Chicago render of references.bib — read once, consumed per chapter
    chapters = _discover_chapters(metrics)
    if not chapters:
        raise SystemExit("no chapter files found under the Part/Chapter hierarchy")

    # Appendix — the pattern catalogue, projected from the catalogue entries into GoF format. Sorts after
    # the Conclusion; the terminal back matter (Colophon, About-the-Author) sorts after the appendices.
    max_part = max(c["part"] for c in chapters)
    appendix = build_appendix_chapters(next_part=max_part + 1)
    backmatter = build_backmatter_chapters(next_part=max(c["part"] for c in appendix) + 1)
    chapters = chapters + appendix + backmatter

    # Resolve symbolic appendix cross-references (`[appendix: <slug>]` → "Appendix <letter>" link) now that
    # every appendix page exists and its letter is known. Rewriting the marker to a plain markdown link here
    # — before the harvest/glossary/float passes below and the per-chapter render — keeps ONE resolution
    # point feeding every downstream consumer (see `_resolve_appendix_refs_md`).
    _appendix_refs = _appendix_letter_map(chapters)
    _bare_refs = _bare_flagship_page_map(chapters)
    _web_refs = _web_redirect_map()
    for c in chapters:
        c["body_md"] = _resolve_appendix_refs_md(c["body_md"], _appendix_refs, _bare_refs, _web_refs)

    # The first chapter of each Part opens with an epigraph (numbered Parts only).
    seen_parts: set[int] = set()
    for c in chapters:
        c["show_epigraph"] = (c["part"] not in seen_parts and not c.get("is_appendix")
                              and not c.get("is_part_page") and not c.get("is_appendix_divider"))
        seen_parts.add(c["part"])

    # Curated concept index — harvest the index-def / index-example tags across all pages in reading
    # order (fails loud on a duplicate def, an unregistered slug, or an example with no def). The per-page
    # anchor maps feed the renderer so each tagged block carries the anchor the index links to.
    concept_registry, page_anchor_maps = _harvest_concept_tags(chapters)
    # {slug: (page_slug, idx-def anchor)} for every concept the book gave a canonical definition site — the
    # drift-proof target set the front glossary links its terms to (see `_link_glossary_sites`).
    gloss_link_map = {
        slug: (slot["def"][0]["slug"], slot["def"][1])
        for slug, slot in concept_registry.items() if slot.get("def")
    }
    # Harvest the glossary annotations (single source of truth for the inline glosses + the back-Glossary).
    _collect_glossary(chapters)

    section_refs = _collect_section_refs(chapters)
    float_entries, ref_map = _collect_floats(chapters, page_anchor_maps)
    ref_map.update(section_refs)
    chapters = _with_contents(chapters)

    # Per-chapter pages. Float numbers are CHAPTER-RELATIVE ("Figure 1.3-1"): the counters reset to 1 at
    # each chapter, keyed to the chapter's <part>.<chapter> id, matching the label map _collect_floats built.
    for i, c in enumerate(chapters):
        if c.get("is_part_page"):
            num_label = f'Chapter {c["part"]}'
        elif c.get("is_appendix_divider"):
            num_label = c["chapter_title"]  # "Appendices" — the reference section's own label
        elif c.get("is_appendix"):
            num_label = "Appendix"
        elif c.get("is_matter"):
            num_label = c["chapter_title"]  # "Preface" / "Conclusion"
        elif c.get("is_coda"):
            num_label = c["chapter_title"]  # the unnumbered coda's kicker is its title, not "§N.M"
        else:
            # The §N.M section locator — the former GLOBAL "Chapter {seq}" ordinal (1-41, web/ePub-only)
            # is retired: chapters are the 8 top-level units, and an N.M unit is a §section.
            num_label = f'§{c["part"]}.{c["chapter"]}'
        kicker = _kicker_html(chapters, i, num_label)
        # `part.chapter` heading number — numbered body chapters (Parts 1-6) get it; front-matter
        # apparatus (part 0), true back matter (post-appendix part — about-the-author, colophon), and the appendix
        # (its own A/B/C locators) stay unnumbered. Display-only: it prefixes the chapter H1 here and, as
        # `section_prefix` below, each `## ` section — and never touches a heading's `{#slug}` id anchor,
        # so cross-refs, index-defs, and glossary pointers keep resolving.
        chap_num = (None if c.get("is_matter") or c.get("is_appendix") or c.get("is_part_page")
                    or c.get("is_appendix_divider") or c.get("is_coda")
                    else f'{c["part"]}.{c["chapter"]}')
        # Display carries the § section mark ("§5.2"); `section_prefix` below stays the bare "5.2" so
        # subsection numbers read "5.2.1", not "§5.2.1".
        chap_num_html = f'<span class="chap-num">§{html.escape(chap_num)}</span> ' if chap_num else ""
        header = (
            '<header class="chap">'
            # An empty kicker (a matter page whose title is its part label — the Conclusion) drops the
            # eyebrow div entirely rather than shipping an empty landmark above the H1.
            + (f'<div class="kicker">{kicker}</div>' if kicker else "")
            + f'<h1>{chap_num_html}{inline(c["chapter_title"])}</h1>'
            + (_epigraph_html(c["part"]) if c.get("show_epigraph") else "")
            + '</header>'
        )
        # Assign this chapter's citation numbers (first-reference order) BEFORE rendering, so inline()'s
        # `[cite:]` superscripts and the Works Cited list below both read the one ordering (BIB-4 mirror).
        _number_citations(c["slug"], c["body_md"], end_references=True)
        cited_keys = list(_CITE_STATE["order"])
        # `## ` sections carry a `part.chapter.N` display prefix wherever the chapter H1 is numbered (body
        # Parts 1-6); front/back-matter apparatus and the appendix stay unnumbered (`chap_num` None).
        section_prefix = chap_num
        # Appendix content pages carry their own locator (`fig_prefix` like "H.9"); number their `## `
        # sections off it (H.9.1, H.9.2, …) so densely cross-referenced appendix arguments are addressable,
        # matching the body-chapter convention. Front-door opening pages (bare-letter `fig_prefix`, no ".")
        # stay unnumbered. Display-only, like the body numbering — never touches a heading's `{#slug}` anchor.
        if section_prefix is None and c.get("is_appendix"):
            _fp = c.get("fig_prefix")
            if _fp and "." in _fp:
                section_prefix = _fp
        body = md_to_html(c["body_md"], anchor_map=page_anchor_maps.get(c["slug"]),
                          section_prefix=section_prefix)
        if not _floats_unnumbered(c):
            body, _fig_n, _tbl_n = _number_floats(body, _chapter_id(c), 1, 1)
        body = _resolve_xrefs(body, ref_map, for_print=False)
        if _stem_to_label(c["slug"]) == GLOSSARY_CHAPTER_LABEL:
            body = _link_glossary_sites(body, gloss_link_map)
        body += works_cited_section()  # Full references live here, never between prose sentences.
        if c.get("is_part_page"):
            body += _roadmap_nav_html(c["part"])  # interactive book-roadmap replaces the flat pill bar (web only)
        # The single left→right sequence bar (Table of contents « … │ THIS CHAPTER │ … » Index), bottom-only.
        nav_bar = _chapter_nav_html(chapters, i)
        foot = f'<div class="book-foot">{html.escape(COPYRIGHT)}</div>'
        # An apparatus one-pager (how-to-read) frames its header + body in a bordered, offset box so it reads
        # as one distinct reference item, not a continuation of the preceding chapter. The nav bar and footer
        # stay OUTSIDE the frame (they are page chrome, not part of the apparatus item).
        if _stem_to_label(c["slug"]) in _APPARATUS_ONEPAGER_LABELS \
                or c["slug"] in _APPARATUS_ONEPAGER_APPENDIX_SLUGS:
            content = f'<div class="apparatus-page">{header}{body}</div>'
        elif _stem_to_label(c["slug"]) == _WHAT_THIS_BOOK_ARGUES_LABEL:
            # The claims-page scoping wrapper (see `.argues-page` CSS) — page chrome (nav bar, footer) stays
            # outside it, exactly like the apparatus-page frame above.
            content = f'<div class="argues-page">{header}{body}</div>'
        elif c.get("is_appendix_divider"):
            # The mode-marker: the H1 (in `header`), then the subtitle in the accent italic, then the author
            # paragraph set left in a measured column. The subtitle is structural, not markdown, so it stays
            # out of the one-<h1> heading stream.
            subtitle = (f'<p class="appendices-divider-sub">'
                        f'{html.escape(c.get("subtitle", ""))}</p>')
            content = (f'{header}{subtitle}'
                       f'<div class="appendices-divider-body">{body}</div>')
        else:
            content = header + body
        # The browser-tab <title>: MAGE-branded, and de-doubled. For matter/divider pages the num_label IS
        # the chapter_title ("Preface"), so the naive `{num_label} · {chapter_title}` join printed "Preface ·
        # Preface"; collapse that to the single label. The divider keeps its mode-marker title, which already
        # names MAGE ("Appendices — The Working References"); every other page ends "— MAGE".
        if c.get("is_appendix_divider"):
            page_title = f'{c["chapter_title"]} — {c.get("subtitle", "")}'
        else:
            descriptor = (c["chapter_title"] if num_label == c["chapter_title"]
                          else f'{num_label} · {c["chapter_title"]}')
            page_title = f'{descriptor} — MAGE'
        c["page_title"] = page_title
        c["main_cls"] = _main_classes(appendix=c.get("is_appendix", False),
                                      part_page=c.get("is_part_page", False),
                                      appendices_divider=c.get("is_appendix_divider", False))
        c["main"] = content + nav_bar + foot
        c["head_meta"] = _chapter_head_meta(c, cited_keys)

    # Index / landing page.
    idx_rows = []
    last_part = None
    for c in chapters:
        if c["part"] != last_part:
            # Same dedup as `toc_html`: a matter part whose sole page carries the part's own name (the
            # Conclusion) skips the group header — the entry beneath already says it. The (possibly
            # empty) header string still occupies a row so the `</ol>` splice below stays positional.
            _hdr = ("" if (c.get("is_matter") and _part_label(c) == c["chapter_title"])
                    else f'<div class="part">{html.escape(_part_label(c))}</div>')
            idx_rows.append(_hdr)
            idx_rows.append("<ol>")
            if last_part is not None:
                idx_rows[-2] = "</ol>" + idx_rows[-2]
            last_part = c["part"]
        ref = _chap_ref(c)
        if ref:
            cnum = ref
        elif c.get("is_appendix"):
            # 'Appendix B — …' → 'B' (each appendix Part carries its own letter)
            m = re.search(r"Appendix\s+([A-Z])", c["part_title"])
            cnum = m.group(1) if m else "A"
        else:
            cnum = "•"
        idx_rows.append(
            f'<li><a href="{c["slug"]}.html">'
            f'<span class="cnum">{html.escape(cnum):>2}</span>{inline(c["chapter_title"])}</a></li>'
        )
    idx_rows.append("</ol>")
    # Back-matter row on the landing page: the autogenerated term index + the figures gallery (both also
    # reachable from every page's INDEX nav button / the List of Figures and Tables page respectively).
    # Linking them here keeps them off the orphan-reachability list.
    idx_rows.append('<div class="part">Index</div><ol>')
    idx_rows.append(
        f'<li><a href="{BOOK_INDEX_SLUG}.html">'
        f'<span class="cnum">{"★":>2}</span>Index (terms)</a></li>'
    )
    idx_rows.append(
        f'<li><a href="{_FIGURES_GALLERY_SLUG}.html">'
        f'<span class="cnum">{"◫":>2}</span>Figures Gallery</a></li>'
    )
    idx_rows.append(
        f'<li><a href="{_BIBLIOGRAPHY_SLUG}.html">'
        f'<span class="cnum">{"❧":>2}</span>Bibliography</a></li>'
    )
    idx_rows.append("</ol>")
    title_block = (
        f'<div class="book-title"><h1>{html.escape(_BOOK_MANIFEST["title"])}</h1>'
        f'{_cover_sub("sub")}'
        # Author · edition · year byline — the family home template's metadata line (the Handbook
        # home renders the same form from its book.yaml); year derives from first_published so the
        # manifest states the date once.
        f'<div class="book-byline">{html.escape(_BOOK_MANIFEST["author"])} · '
        f'Edition {html.escape(_BOOK_MANIFEST["edition"])} · '
        f'{html.escape(_BOOK_MANIFEST["first_published"][:4])}</div>'
        # PDF edition — a CI-published artifact at book/mage-book.pdf on the deployed site (a purely-local
        # checkout without the CI render will 404 this; that is expected).
        # Companion cross-link — `se-handbook/` is a sibling subdir at publish time (the relocation step
        # rewrites it to `../se-handbook/` when this page moves into book/mage-book/; see
        # tools/publish_book_layout.py). Like the PDF, it 404s on a purely-local checkout; expected.
        f'<div class="book-download"><a href="{_PDF_FILENAME}">{_DL_ICO_PDF}Download the PDF edition ↓</a>'
        # ePub edition — the reflowable sibling (book/book_epub.py, the 4th IR projection), published
        # by CI beside the PDF; like the PDF it 404s on a purely-local checkout, which is expected.
        f'<a href="{_EPUB_FILENAME}">{_DL_ICO_EPUB}Download the ePub edition ↓</a>'
        '<a href="se-handbook/index.html">Read the companion book: SE Handbook →</a></div>'
        '</div>'
    )
    foot = f'<div class="book-foot">{html.escape(COPYRIGHT)}</div>'
    # The landing TOC + the book's own cover in one responsive row: cover to the RIGHT of the TOC on a
    # wide screen, moved to the TOP at a small size on narrow/phone (see the `.idx-cover` CSS).
    cover_img = (f'<img class="book-cover-side" src="assets/cover-thumb.png" '
                 f'alt="{html.escape(_BOOK_MANIFEST["title"])}">')
    # "Contents" heading above the list — the family home template's counterpart of the Handbook
    # home's `## Contents`; the list beneath keeps this book's own sectioned structure.
    landing_main = (title_block + '<div class="idx-cover"><div class="idx">'
                    + '<h2 class="idx-contents">Contents</h2>' + "\n".join(idx_rows)
                    + "</div>" + cover_img + "</div>" + foot)

    # Book length — auto-computed from the rendered prose of every page (fresh each build, never hardcoded).
    # Printed to stdout (tools report their results) and rendered onto book-index.html as a "Book length" table.
    word_counts = compute_word_counts(chapters)
    _print_word_counts(word_counts)
    _write_word_counts(word_counts)

    bib_main, bib_meta = build_bibliography_page(chapters, chapters[-1]["slug"])
    fig_count = sum(1 for e in float_entries if e["kind"] == "fig")

    # The four generated pages, as the same record shape the chapter loop produced (`nav_title` is the
    # label the emitter's nav uses; chapters derive theirs from `_pager_label`).
    extras = [
        {"slug": "index", "nav_title": "Home", "main_cls": "wrap", "head_meta": "",
         "page_title": f"{_BOOK_TITLE} — Contents", "main": landing_main},
        {"slug": BOOK_INDEX_SLUG, "nav_title": "Index (terms)", "main_cls": "wrap", "head_meta": "",
         "page_title": f"Index · {_BOOK_TITLE}",
         "main": build_index_page(chapters, concept_registry, word_counts=word_counts)},
        {"slug": _FIGURES_GALLERY_SLUG, "nav_title": "Figures Gallery", "main_cls": "wrap",
         "head_meta": "", "page_title": f"Figures Gallery · {_BOOK_TITLE}",
         "main": build_figures_page(chapters, float_entries)},
        {"slug": _BIBLIOGRAPHY_SLUG, "nav_title": "Bibliography", "main_cls": "wrap",
         "head_meta": bib_meta,
         "page_title": f"Bibliography · {_BOOK_TITLE}", "main": bib_main},
    ]

    # The web gallery also uses this standalone reference to number its artwork.
    # It is separate from the book's reading sequence.
    float_reference = _list_of_floats_chapter(float_entries, for_print=False)
    extras.append({"slug": float_reference["slug"], "nav_title": float_reference["chapter_title"],
                   "main_cls": "wrap", "head_meta": "", "page_title": float_reference["chapter_title"],
                   "main": "<h1>List of Figures and Tables</h1>" + md_to_html(float_reference["body_md"])})
    print(f"rendered {len(chapters)} chapter page bodies + {len(extras)} generated pages "
          f"({fig_count} figures)")
    return chapters, extras


if __name__ == "__main__":
    args = sys.argv[1:]
    # `--pdf` builds the native print edition and a fresh EPUB; default is the WEB build —
    # which, since the C3 publish swap, IS the MkDocs emission: build_pages() renders every page body
    # and book/book_mkdocs.py projects the tree (the blockquote-placement gate runs there, over the
    # emitted bodies). `--pdf` also emits the per-section review PDFs, which book-manifest.json
    # declares LOCAL-ONLY — so a publication run skips them, and `--no-split` skips them anywhere.
    if "--pdf" in args or "--rebuild-all" in args:
        try:
            _configure_pdf_rebuild(args)
        except ValueError as error:
            print(f"ERROR: {error}", file=sys.stderr)
            raise SystemExit(2)
        rc = build_pdf()
        if rc == 0:
            import book_epub
            rc = book_epub.main([])
        if rc == 0 and _pdf_split_enabled(args):
            rc = build_pdf_split() or rc  # section PDFs are additive; a section failure surfaces as nonzero
        raise SystemExit(rc)
    # `--verify-pdf` runs ONLY the content-integrity gate over an existing book/mage-book.pdf (CI reuses it).
    if "--verify-pdf" in args:
        pdf = HERE / _PDF_FILENAME
        if not pdf.is_file():
            print(f"ERROR: {pdf} not found — run `--pdf` first.", file=sys.stderr)
            raise SystemExit(2)
        raise SystemExit(verify_pdf(pdf))
    # Default = the web build: delegate to the emitter, which calls build_pages() and projects the
    # MkDocs tree (the ONE web edition since the C3 publish swap; `--mkdocs` is no longer a mode).
    import book_mkdocs
    raise SystemExit(book_mkdocs.main(args))
