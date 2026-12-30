# AGENTS.md — the book's format, build, and conventions

*3D Printing Production Software* renders from markdown source into a small static HTML site by
`book/build_book.py` (stdlib-only, no dependencies). This file is what a new contributor or agent
needs to build and edit the book correctly. It also specifies the **index-annotation method** — a
proposed way to point index entries at curated concept anchors instead of raw text occurrences.

Companion: `book/README.md` is the short author's-eye view; this file is the full format+build reference
and the design record for the annotation work.

### Fictional provider and agent names

In the author's DocAble narrative, use `\AgentName{}` for the principal coding agent
and `\ProviderName{}` for its provider. Their definitions in
`latex/narrative-names.tex` render Bernard in monospace and AICorp in roman type.
The native-source projection expands these definitions before processing nested
notes, so HTML, EPUB, and PDF share the convention. Keep the empty braces at use
sites to delimit the command before spaces or possessives.

The Author's Note explains that only the names are fictional. Use brackets around
a substituted name in a genuine quotation. Preserve original evidence records,
experimental configurations, published findings, external case studies, citations,
and factual institutional acknowledgments. Generic technical discussion still
refers to agents, harnesses, and foundation models, as appropriate.

---

## 1. How to build

- **Canonical:** from the catalogue root, `python3 catalog.py build`. It renders every catalogue entry,
  regenerates the census views, and — as one of its stages — invokes the book renderer. It also runs a
  **BLOCKING orphan-reachability gate** over the book pages (a page rendered but linked from nowhere
  fails the build).
- **Book only:** `python3 book/build_book.py` renders just the book (stdlib-only, runs on a fresh
  checkout with nothing installed).
- **Print and ebook:** `python3 book/build_book.py --pdf` builds the native LaTeX PDF,
  a fresh `book/mage-book.epub`, and all numbered chapter, appendix, and front/back-matter PDFs
  (`book/mage-book-NN-Section.pdf`); any failed edition stops the build. Pre-push runs this complete
  build. **CI does not build the per-section PDFs** — `book-manifest.json` declares them `local-only`
  (review artifacts, never published), and `build_book.py` derives that from the declaration, so the
  publication run emits the whole-book PDF and the EPUB alone. Use `--no-split` for a local build
  that deliberately omits the partials.
  For EPUB alone, run `python3 book/book_epub.py`. The EPUB
  build verifies that generated Markdown matches the native manuscript, then packages the current
  web page bodies and the native cover. It validates the container and internal links before
  replacing the previous edition; failure stops publication. `python3 book/book_epub.py --check`
  validates an existing EPUB without rebuilding it. CI publishes both downloads at
  `/book/mage-book/`, and the book landing page links to them.
- **Word counts:** Every build that renders the book pages writes
  `book/mage-book-word-counts.json` from the same `WordCounts` used for its printed breakdown.
  This local, ignored, deterministic report includes each chapter, front/back matter, all published appendices,
  subtotals, and the total. `version: 1` and `counting_method: mage-rendered-prose-v1` identify
  the schema and method: rendered prose tokenized on whitespace, excluding code/Mermaid blocks,
  captions, SVG diagrams, HTML metadata, and image alt text. These are manuscript prose counts,
  not words extracted from the typeset PDF; rendered citation notes remain included. The report
  compares the **total including all published appendices** with the author’s 110,000-word target and records
  remaining headroom. `python3 book/wordcount.py --json` uses the identical schema and counter
  without a full build; `--band N` overrides only its comparison target. The report is not currently
  included in the published Pages artifact.
- **Never hand-edit the `.html`.** Every page is generated and overwritten on the next build. Edit the
  markdown source, then rebuild.
- **Mermaid needs `mmdc` on `PATH`.** The build renders each ` ```mermaid ` fence to a static SVG through
  `book/node_modules/.bin/mmdc` and fails loud if it is absent. A draft or writer agent that renders a
  diagram outside the build (to eyeball it) must first `export PATH="/opt/homebrew/bin:$PATH"` so `node`
  and `mmdc` resolve — agent shells strip that directory, so `mmdc` reads as "not found" without it.
- **Long verification runs synchronously, never backgrounded.** The full check
  (`python3 catalog.py validate && python3 catalog.py build && python3 catalog_tests.py`) can exceed the
  600-second shell cap. Run it as one foreground call with the tool timeout raised (or poll it in-turn) and
  wait for it inline; do NOT background it and end the turn on a completion notification — the parent reads
  your final output, not a pending process, so a turn that exits waiting lands nothing.

**What the build emits, all flat in `book/`:**

- One `<slug>.html` per chapter (e.g. `3.1-from-engineering-models-to-enforcement.html`), where `<slug>` is the
  source file's stem.
- `index.html` — the landing / table-of-contents page.
- `appendix-handbook.html`, `appendix-practicing-mage.html`, and `appendix-teaching-mage.html` — the three appendix openings,
  followed by eleven Appendix A sections, four Appendix B sections, and five Appendix C sections
  (`appendix-a-*.html`, `appendix-b-*.html`, and `appendix-c-*.html`).
- `book-index.html` — the autogenerated term index.
- `catalogue-figure.html` — a rewired copy of the catalogue's clickable mechanism-map figure (its chips
  re-pointed to the in-book appendix patterns).

---

## 2. Source layout — the Part/Chapter hierarchy

The **directory tree encodes the ordering**. A chapter lives at `part<N>/<N>.<M>-<slug>.md`, so the part
number and chapter number are explicit in the path. The build walks the tree, derives `PART.CHAPTER`
from the path, and reads the title metadata from each file.

Main-chapter sections, including summaries and codas, retain their section numbers in the body,
contents, and PDF bookmarks. Do not mark these closings `coda: true` (the legacy flag suppresses
numbering). Appendix section bookmarks belong beneath their appendix, not alongside chapter
bookmarks. The PDF build checks numbered section bookmarks against the manuscript records.

```
book/
  frontmatter/    0.0-acknowledgments.md … 0.5-preface.md (6 chapters)                              (Part 0 — Front Matter)
  part1/          1.1-the-printer.md … 1.5-the-new-engineering-problem.md (5 sections)                          (Part 1 — The New Engineering Problem)
  part2/          2.1-context-is-the-first-modeling-problem.md … 2.7-modeling-summary.md (8 chapter files)  (Part 2 — Modeling)
  part3/          3.1-from-engineering-models-to-enforcement.md … 3.6-alignment-summary.md (6 sections)              (Part 3 — Alignment)
  part4/          4.1-the-dynamics-of-mage.md … 4.5-mage-in-motion-summary.md (5 sections)     (Part 4 — MAGE in Motion: Engineering Through Models)
  part5/          5.1-software-factory.md … 5.5-engineering-the-factory.md (5 chapters)             (Part 5 — DocAble Among Other Software Factories)
  part6/          6.1-toward-a-theory-of-mage.md … 6.5-what-the-theory-claims.md (5 chapters)       (Part 6 — The Theory)
  part7/          7.1-reorganization-of-se.md … 7.5-what-cannot-be-delegated.md (5 chapters)        (Part 7 — The Profession)
  data/metrics.json          # headline numbers, referenced from prose via {{token}}
  assets/                     # figure assets (inline SVGs, rasters)
  appendix-handbook/           # Appendix A compatibility projections
  appendix-practicing-mage/    # Appendix B compatibility projections
  appendix-teaching-mage/      # Appendix C compatibility projections
  index-terms.md             # curated supplement to the term index
```

- **Part numbers:** front matter is Part 0, the numbered chapters are 1–8, and the top-level
  Conclusion is Part 9 in the internal assembly. Appendix parts follow it; displayed A/B/C
  letters come from the shared publication roster.
- **The filename's leading digit must match its directory** — a `2.1-…md` under `part1/` fails the build
  loud (guards a misfiled chapter).
- **Chapters sort by `(part, chapter)`.** A stray non-`<N>.<M>-` file in a part dir is skipped, not
  rendered.

### Chapter metadata

Each chapter carries two HTML-comment fields, read by the build:

- `<!-- part-title: … -->` — the Part's display title.
- `<!-- chapter-title: … -->` — the chapter's title (used in the header, TOC, and pager).

The leading `# …` H1 is **dropped on render** (the header comes from metadata), so keep or change it
freely. Front and back matter render without a "Chapter N" kicker.

### Epigraphs

The per-Part opener epigraphs were removed (author's call) — `_PART_EPIGRAPHS` in `build_book.py` is
the empty mechanism, kept should they ever return. The book's one epigraph is the Conclusion's Tennyson
(*Ulysses*) opener, authored inline in `conclusion/9.1-the-part-that-stays-yours.md` and pinned to the
main column by the `<!-- epigraph -->` marker.

### Copyright footer

Every page footer carries `© James C. Davis, 2026–present` (the `COPYRIGHT` constant). It is emitted by
the build; do not add it to prose.

### Searching the prose — `findprose.py`, never `grep -F`

The markdown is **hard-wrapped**, so most sentences straddle a newline (measured in
`part5/5.2-inside-docables-software-factory.md`: 576 of 884 prose lines, 65%, continue onto the next).
`grep -F "several words in a row"` therefore returns **nothing** whenever the phrase crosses a wrap —
and that zero reads as *"the text is missing,"* which is how present sentences get reported as
deletions. Use the wrap-safe search instead:

```bash
python3 book/findprose.py "developed ways to organize production and to specify"   # → book/part5/00-part-intro.md:8
python3 book/findprose.py --from-file checklist.txt                                # preservation checklist: per-phrase ✓/✗
python3 book/findprose.py --list-corpus                                            # exactly which files it searches
```

It flattens every whitespace run — the wrap's newline included — before matching, then maps the hit
back to the real `file:line` where it starts. Several phrases give a ✓/✗ checklist with a summary
count, and the exit code is 0 only when **every** phrase was found, so a preservation check composes in
a `&&` chain. Defaults: case **sensitive** (`-i` relaxes), HTML comments **searched** (a
`<!-- point: … -->` claim is a legitimate target; `--no-comments` drops them), and typographic quotes
folded to ASCII on both sides — the print renderer smart-quotes `'` into `’`, so a phrase copied out of
the rendered book would otherwise miss ASCII source silently. `--in PATH` narrows the corpus;
`--selftest` re-checks the line mapping against an independent oracle.

Single words are still fine with `grep`. Phrases are not.

---

## 3. Authoring conventions and directives

The renderer understands a small markdown subset plus a few directives. All directives are HTML comments
so they stay invisible if the markdown is read raw.

- **Figures — `<!-- figure: <path> | <caption> -->`.** `<path>` is relative to `book/`. An `.svg` asset
  is **inlined** (its own `<title>`/`<desc>`/`aria-*` survive, and there is no external request to 404);
  any other extension is wrapped in `<img alt="<caption>">`. A missing asset **fails the build**.
- **Interactive figures — `<!-- figure-iframe: <path> | <caption> | <a11y-title> -->`.** Renders a
  `<figure>` with an `<iframe>` preview plus a through-link. Used to surface a self-contained catalogue
  figure page (whose internal links are book-relative) live, without splicing its styles/scripts inline.
  The `<iframe>` carries a required accessibility `title`. A missing target page fails the build. This is
  how the appendix embeds the rewired mechanism map.
- **Float labels + cross-references — `<!-- label: <key> -->` and `[ref:<key>]`** (LaTeX `\label`/`\ref`).
  Arm a `<!-- label: <key> -->` on the line **immediately before** a float (figure / table / standalone
  mermaid) to give it a stable cross-ref key; write `[ref:<key>]` in prose and the build renders it as a
  linked **"Figure N"** / **"Table N"**, the number **derived** from reading order (never hand-authored).
  A `[ref:]` to an unknown key **fails the build**. **Rule:** every numbered float must be *introduced* —
  carry a `<!-- label: -->` and be named by a `[ref:]` in the prose **before** it, so no float drops in
  cold. Enforced by `tests/book.py` rule `book-float-ref` (walks the typed book IR, `book/book_ir.py`);
  suppress a deliberate exception with `<!-- noqa: book-float-ref — <reason> -->`.
- **Metrics tokens — `{{token}}`.** Recurring numbers (weeks, LoC, costs) live in `data/metrics.json`.
  Reference them from prose as `{{token}}`; the build substitutes the value. An **unknown token fails
  loud** — a mistyped placeholder stops the build rather than shipping `{{typo}}`. Keys prefixed with `_`
  in the JSON are notes, not tokens. **Edit the number in the JSON, never in the prose.**
- **Headings.** `#`, `##`, `###`. A trailing `{#slug}` on a heading sets a stable `id` anchor and is
  stripped from the visible text (the appendix uses this so the mechanism-map figure can deep-link each
  pattern).
- **Gap markers.** A block starting `[FILL IN: …]` or `[MORE CHAPTERS FOLLOW: …]` renders as a visible
  callout box — the draft's to-do markers, deliberately shown.
- **Also supported:** unordered lists (`- `), blockquotes (`> `), fenced code blocks. A ` ```mermaid `
  fence renders as a live diagram (Mermaid runtime is loaded only on pages that need it — the appendix).
  Inline: `**bold**`, `*italic*`, `[text](url)`, and `[[slug|text]]` abstraction citations (link into the
  catalogue's glossary).
- **Blockquote placement is DECLARED, never inferred.** A `>` blockquote with no marker and no
  recognized lead (`**Term.**`, `**The … Thesis.**`, a `###` title) FAILS the build (the
  blockquote-placement gate; `book/lint_blockquote_placement.py`) — in HTML it would silently float to
  the right rail while the PDF sets it in-column. An em-led `*A footnote on …*` aside is NOT exempt:
  the em-lead convention is no longer an accepted declaration, so an unarmed em-led quote fails the same
  gate — every rail sidenote carries an explicit `<!-- sidenote -->`. Arm every quote with its routing:
  `<!-- inline-quote -->` / `<!-- epigraph -->` for the main reading column, `<!-- sidenote -->` for a
  deliberate right-rail aside, on the line directly above the `>` block.

Inset pseudocode uses an ordinary `verbatim` block in the canonical LaTeX source. The shared print style supplies a thin rectangular frame inside `bookbox` insets; the HTML inset code style supplies the same grouping. Keep short assertions on one line when they fit, and preserve meaningful indentation. Do not hand-draw per-example frames.

### The figure register — hand-SVG for the book proper, Mermaid for the appendix

The book draws its figures two ways, split by where they sit:

- **Book proper (Part 1–6 + frontmatter) → hand-authored inline SVG.** Every figure in the narrative
  chapters is a hand-drawn `.svg` in `assets/`, inlined via `<!-- figure: -->`. These carry the argument's
  *shape*, so they earn deliberate composition — chosen geometry, the umber-monograph palette, real
  typography.
- **Appendix fills → Mermaid.** The GoF pattern fills (`appendix-fills/`) render their `### Structure`
  diagram from a ` ```mermaid ` fence, themed by the shared `assets/mermaid-config.json`.

This inverts the portable drawing default (the `self-communicate` skill's *Mermaid-first, hand-SVG only
when it can't* rule). The inversion is deliberate, and the reasons are three:

- **The register-shift is the signal.** A hand-drawn figure reads as *narrative* — a picture composed for
  this argument. A Mermaid diagram reads as *reference* — one node-and-edge schema in a long, uniform
  catalogue. The book proper narrates; the appendix references. Letting the drawing medium track that
  split tells the reader which mode they are in before they read a word.
- **Mermaid earns its keep on the churn-y appendix.** The appendix holds dozens of structurally similar
  pattern diagrams that get added and reworded constantly. Mermaid is text: it diffs like code, rebuilds
  in the same pass as the prose, and cannot silently fall out of date. That payoff lands precisely where
  the volume and churn are — not on the handful of stable, bespoke narrative figures.
- **The coherence controls split to match.** Two mediums, two guarantees. The hand-SVGs are held on-system
  by the `figure_styles` token block (the padding / stroke / type / arrow SSOT) plus the overflow sensor
  (text-fits-its-box), with palette and font membership gated by design-token-drift. The Mermaid appendix
  is held by the single shared theme projected from the same design tokens. One visual system, enforced
  through the control each medium needs.

**So:** draw a Part 1–6 figure by hand (start from `figure_styles`; run `lint_design_token_drift.py` and
`lint_figure_overflow.py` before saving). Draw an appendix Structure diagram in Mermaid. Do not reach for
Mermaid inside a narrative chapter, and do not hand-roll an SVG for an appendix fill.

### Figure review and PDF publication

The web edition uses the original color artwork. PDF assembly reads
`book/tikz/publication.json`: unreviewed figures show the color original followed by the
native black-and-white drawing; entries in `approved_monochrome` use only the native
drawing. Add the stable source path (for example, `book/assets/book-map.svg`), approval
date, and reason after author approval. Figure numbers are not stable identifiers.

`tools/mage_tikz_review.py` replaces only the graphic in an approved figure, preserving
its numbered caption, label, alternate text, and links. The same policy covers chapter
navigation maps. All native drawings still pass the monochrome, layout, typography,
and link checks. Unknown or unused approval entries fail the build. Existing monochrome
originals remain listed separately in `book/tikz/monochrome-originals.json`.

Build normally with `python3 book/build_book.py --pdf`. The generated
`book/latex/build/figure-pairings.json` records both pending pairs and approved standalone
black-and-white figures. Do not edit generated chapters or remove color source assets;
the web build continues to use them.

### Chapter openings

Each of the seven chapters opens with its title, one approved black-and-white
navigation map, the chapter question, and a **Key Ideas** box. Chapters 2 and 3
retain the named Modeling Principle and Alignment Principle inside that box.
Introductory prose follows directly, without repeating the chapter title or
adding an Introduction heading. Vocabulary bands are omitted; their source
inventory remains available to other consumers. Verify that the question and
Key Ideas stay together at normal body size and that chapter links and contents
entries still point to the opening page.

### Figure scale and placement

The letter-sized MAGE edition uses 11-point Source Serif 4 with 13.6-point line
spacing, indented paragraphs, and a modest paragraph gap. These settings follow
the textbook typography trial informed by the authors' [Deep Learning template](https://github.com/goodfeli/dlbook_notation/blob/master/notation_example.tex).
Figure labels retain Source Sans 3 and their reviewed sizes; body-layout changes
do not approve or alter the color/monochrome pairings.

The reading guide places its compact, approved monochrome map in a 45%-width
right column beside the chapter overview and reading routes. Its opening and two
signposts span the page. Fixed columns avoid `wrapfig` conflicts with tagged
paragraphs and lists. Verify that the complete guide occupies one page at normal
body size when changing its content or the shared typography.

Size a teaching figure for its informational complexity and readable labels, not simply the
available page width. A compact conceptual diagram may occupy 40–65% of the text width;
use full width when its relationships or labels need it. Those percentages are starting
points, not scaling targets: recompose an oversized drawing before reducing its type below
the book's figure typography floor. Preserve consistent typography across chapters.

Prefer a narrow centered figure when it needs its own reading sequence. Consider a wrapped
figure beside ordinary explanatory prose when the diagram and a short caption fit naturally.
Do not wrap within an inset, beside a list, or across a heading. Inspect the compiled PDF for
narrow text columns, collisions, stranded captions, and unstable page breaks; fall back to
centered placement when wrapping degrades the reading sequence. Preserve accessible tagging,
figure numbering, links, and the color/monochrome review policy in either layout.

`book/data/figure-print-layout.json` records reviewed widths by stable figure label. A reviewed exhibit can set `flush_after: true` when it must precede the following discussion; this flushes the original and its publication companion before later prose. The support-ratio exhibit uses this boundary to stay ahead of the counterfactual field note.
The print projector applies them to original artwork while preserving captions and
alternate text. Native monochrome review drawings keep their authored point sizes.
The current tagged-PDF wrapfig probe produces placement warnings, so this edition
uses narrow centered figures until a wrapped placement passes those checks.

Reviewed compact figures inside worked insets can declare `inset_placement: "flow"` alongside their centered print width in `book/data/figure-print-layout.json`. The print projector keeps the native manuscript bookbox intact and renders each reviewed figure as an ordinary nearby float with a fitted inset-colored panel. Full-book monochrome partners inherit the panel at their unchanged native size. Every figure in a given inset must opt in together so deferred and immediate caption construction cannot reorder the figure counters. Unlisted inset figures retain the existing decorated-page behavior.

### Data from the case study — show the evidence, not just the number

This book's differentiator is that the real system produces **actual measurements**, and it shows them. A
`#### Data from the case study` section (the pattern set in 4.1) grounds an abstract claim in what
happened on the real system. **Where the data supports one, present it as a chart or table — not prose
numbers alone.** A paired before/after bar chart, or a small table of measured figures, carries
conviction a sentence of numbers cannot — and it is precisely what a hand-wavy AI-engineering book cannot
offer. Prose-only is the fallback, for a single figure or a genuinely un-chartable result.

- **Draw charts from our own data, never mocked.** Every figure must be regenerable from a committed
  data file (a CSV, `data/metrics.json`, a pilot's result table), so a reader — and a later editor — can
  trace the picture back to the measurement. Emit `.svg` so the chart drops into the `<!-- figure: -->`
  mechanism above.
- **Pin every case-study number to where it was measured**, so editing the measurement cannot silently
  rot the claim that leans on it (the cross-reference control — manifest + gate — enforces this).

---

## 4. The published appendices

`_PUBLISHED_APPENDICES` in `build_book.py` is the publication roster shared by web,
EPUB, full PDF, standalone PDF selection, and native-source discovery. It selects:

- **A. MAGE Engineering Blueprints:** Reading and Adapting the Blueprints;
  Model-Driven Deployment, Controlled Mutation, and Governed Delegation;
  Maintaining the Machinery.
- **B. Practicing MAGE:** Getting Started, Brownfield Migration, Operating a GEE,
  and Measuring MAGE.
- **C. Teaching with MAGE:** Teaching Engineering in the Age of Delegation,
  Organizing a Course Around MAGE, Project-Based Learning Grounded in Regulation,
  Assessing Engineering Competence, and Accompanying Teaching Materials.

Author the corresponding native `.tex` and `.assets.json` files under
`latex/sources/appendix-handbook/`, `latex/sources/appendix-practicing-mage/`, and
`latex/sources/appendix-teaching-mage/`.
Register new sources in `latex/native-sources.json`, then run
`python3 tools/mage_latex.py sync` from the repository root. The shared appendix
builder assigns section and figure locators and resolves symbolic cross-references.
A missing selected source is a build error.

The old A–J directories, divider sources, catalogue fills, and their native-manifest
rows are retired publication inputs retained for research, source checks, and
catalogue consumers. Complete originals are also preserved in the single cutting-room
archive. Do not infer publication membership from the existence of a source directory.
The catalogue retains its seven stacks and ten operator cards; the book's selection
does not redefine those inventories. PDF card-presence and page-span checks apply
only to explicitly published cards.

The former GoF-pattern and Mermaid-fill instructions elsewhere in this file describe
legacy catalogue projections, not the current appendix assembly. New handbook figures
follow the book's paired color/native figure workflow. The navigation/reconstruction
pilot is excluded from publication; its research records are retained.

---

## 5. The index system — autogenerated term index

`book-index.html` is generated by merging term sources, occurrence-scanning the prose, and emitting an
alphabetized index. It is a **soft, best-effort** index: a term that never appears in the prose is
dropped, so the index lists only findable terms.

**Term sources (merged, de-duplicated):**

1. **The self-communicate lexicon** — the catalogue's house vocabulary (the bold first-column terms of
   the lexicon table), read at build time. Covers the appendix + technical terms automatically.
2. **`book/index-terms.md`** — the book's own curated concepts and proper nouns (bulleted; may carry an
   `@ch..` primary-chapter hint that is stripped for matching).

**Scan and rank:** for each candidate term, the build scans every chapter + appendix page. A page where
the term appears in a **heading** ranks above a body-only mention; ties break on reading order.
References are **capped per term** (currently 4) so the index reads curated, not a frequency dump.
Terms shorter than 3 characters are skipped. A `/`-run in a term ("runbook / playbook") matches either
alternative; a trailing `(qualifier)` is dropped for matching.

---

## 6. Index annotations — curated concept entries

**The need.** The current index is occurrence-driven: it lists the pages where a term *appears*, ranked
by a heading heuristic. That answers "where is this word?" but not "where is this concept *defined*, and
where is it *exemplified*?" For a concept like the semantic gap, a reader wants the defining paragraph
first, then its worked examples — not a ranked list of every mention. The method below lets an author
place **curated anchors** at the canonical paragraph and its examples, and have the index emit a
concept-shaped entry that leads with them.

This is a **design** for the annotation method. Implementing the tags in the renderer, and authoring the
tags across the book, are follow-ups (see §6.5) — not part of this document's change.

### 6.1 Annotation syntax

Two HTML-comment tags, placed on their own line at (or immediately before) the canonical paragraph or
heading. HTML comments match the book's existing directive style, stay invisible if the markdown is read
raw, and survive the block splitter.

- `<!-- index-def: <concept-slug> -->` — marks the **definition** of a concept. At most one per concept
  across the whole book (a second is a build-loud error — a concept has one canonical definition).
- `<!-- index-example: <concept-slug> -->` — marks an **example** of a concept. Any number, across any
  chapters.

`<concept-slug>` is a stable kebab-case id (e.g. `semantic-gap`, `loop-engineering`). The renderer turns
each tag into a stable anchor on the enclosing block: `id="idx-def-<slug>"` for a definition,
`id="idx-ex-<slug>-<n>"` for the n-th example (numbered in reading order). The tag itself renders to
nothing visible — only the anchor is emitted on the following block.

**Concept registry.** The set of concept slugs and their display names lives in a small curated list —
extend `book/index-terms.md` with a `concept:` line form, e.g. `- concept: semantic-gap | The semantic
gap`, so the display name is authored once and not scraped from prose. A tag whose slug is not in the
registry is a build-loud error (catches a typo before it silently drops the concept).

### 6.2 How the index generator consumes them

At build time, before the occurrence scan, the generator walks every chapter + appendix page for the two
tags and records, per concept slug: the one definition anchor `(page, id)` and the ordered list of
example anchors `[(page, id), …]`. It then emits a **curated concept entry** in this shape:

```
SEMANTIC GAP
  definition of: 3.3
  examples of:   3.2  3.3  4.5
```

where each locator is a link to the specific anchor (`3.3-…html#idx-def-semantic-gap`, etc.), using the
same short page label (`N.M` / `Appendix A` / `Preface`) the occurrence index already uses.

**Composition with the occurrence scan (curated first, occurrence as fallback):**

- A concept that has at least one `index-def` or `index-example` tag renders as a **curated entry** (the
  `definition of:` / `examples of:` shape). Its curated anchors replace the occurrence-scan refs for that
  term — the author has said where the significant sites are.
- A term with **no** curated tags falls back to the existing **occurrence entry** (the capped, ranked
  page list). Nothing regresses: the annotation method is purely additive.
- The two entry kinds interleave alphabetically in one index. A curated entry is visually distinguished
  (the `definition of:` / `examples of:` sub-lines) from a bare occurrence entry (a comma-run of page
  links).
- If a concept slug also matches a lexicon/`index-terms` display term, the curated entry **wins** (the
  occurrence entry for that term is suppressed, so a concept is not listed twice).

### 6.3 Worked examples — "Observability" and "Quality"

These two are the sharpest illustration of why a curated entry beats an occurrence scan. Each is a bare
word that appears **many times** across the book — in prose, in headings, in the appendix. An occurrence
scan gives the reader a ranked list of page hits and no way to tell the defining paragraph from the
twentieth passing mention. What the reader actually wants is the one paragraph that **defines** the
concept and the handful that **exemplify** it. The annotation tags mark exactly those.

**Observability.** Define it once (say, in the governed-environment or lifecycles material), then tag its
worked examples where the book discusses the event bus, the cron-alerts gate, and diagnosability-driven
signals.

At its defining paragraph:

```markdown
<!-- index-def: observability -->
**Observability** is the property that a running system exposes enough signal to explain
what it did and to catch what went wrong — the sensors that make a failure legible before
it becomes an incident. …
```

At two example paragraphs (the typed event bus; the cron-alerts gate):

```markdown
<!-- index-example: observability -->
The typed event bus is the substrate here: every mechanism that emits a topic owns the
observability for it end-to-end — the baseline-healthy shape, what-looks-wrong, and the
playbook entry ship with the emitter …
```

```markdown
<!-- index-example: observability -->
The cron-alerts gate turns an unresolved high-severity alert into a hard stop on new
work-dispatch — observability that doesn't merely report but blocks …
```

Register the concept once in `book/index-terms.md`:

```markdown
- concept: observability | Observability
```

**Resulting index entry** in `book-index.html`:

```
OBSERVABILITY
  definition of: 3.2
  examples of:   3.5  4.5
```

where `3.2` under `definition of:` links to `#idx-def-observability`, and each `examples of:` locator
links to its `#idx-ex-observability-<n>` anchor. The old occurrence entry for "observability" — which
would have listed a long comma-run of undifferentiated page hits — is suppressed in favour of this
curated one.

**Quality** follows the same shape: one `<!-- index-def: quality -->` at its defining paragraph, then
`<!-- index-example: quality -->` at the paragraphs that exemplify it across **correctness**,
**conformance**, and the **testing-onion** material — yielding `QUALITY` / `definition of: <link>` /
`examples of: <link> <link> <link>`.

**Seed list.** These two, plus concepts like **the semantic gap** (defined in 3.3), **loop engineering**,
and **the drift gate**, are the seed set the later walk-the-book pass (§6.5) will expand into the full
concept registry.

### 6.4 Why this shape

- **Curated over scraped.** The author names the definition and the examples; the index stops guessing
  which mention matters via a heading heuristic.
- **Additive and safe.** Untagged terms keep their occurrence entry, so the book indexes fully before any
  tag is authored, and improves concept-by-concept as tags land.
- **Stable anchors.** The `idx-def-`/`idx-ex-` ids are deep-linkable and survive re-rendering, so
  external references and the concept links stay valid.

### 6.5 Follow-ups (NOT part of this change)

1. **Implement the tags in the renderer.** Extend `build_book.py`'s index generator to (a) recognize
   `index-def` / `index-example` comments in `md_to_html` and emit the anchors; (b) collect them across
   pages; (c) read the `concept:` registry lines from `index-terms.md`; (d) emit curated concept entries
   and suppress the matching occurrence entries; (e) fail loud on a duplicate `index-def`, an unregistered
   slug, or an example with no definition.
2. **Walk-the-book authoring pass.** Once the tags are implemented, do a pass over the chapters to (a)
   enumerate the concept list (the `index-terms.md` concepts are the seed), and (b) place `index-def` at
   each concept's defining paragraph and `index-example` at its worked examples.

---

## 7. Quick checklist for editing the book

- Edit markdown under `part<N>/`, `frontmatter/` — never the `.html`.
- Checking whether a sentence is still present → `python3 book/findprose.py "<phrase>"` (or
  `--from-file` for a whole checklist). **Never `grep -F` a multi-word phrase** — the source is
  hard-wrapped, so grep's zero means "crossed a newline" far more often than "deleted" (§2).
- New recurring number → `data/metrics.json`, referenced as `{{token}}`.
- New figure → drop the asset in `assets/`, reference with `<!-- figure: assets/<file> | caption -->`,
  and **introduce it**: put `<!-- label: <key> -->` on the line above it and name it with a `[ref:<key>]`
  in the prose before it (same for any table or standalone mermaid — see the float-labels convention in §3).
  A Part 1–6 figure is hand-SVG, an appendix Structure diagram is Mermaid (the figure-register split, §3);
  for a hand-SVG start from the `figure_styles` token block and run `book-models/lint_design_token_drift.py`
  + `book-models/lint_figure_overflow.py` before saving.
- New appendix Structure/Sample Code → `appendix-fills/<role>/<slug>.md`, keyed by the entry slug.
- New index concept → register in `index-terms.md`; annotate per §6 once the tags are implemented.
- Rebuild with `python3 catalog.py build` (runs the reachability gate); commit both the source and the
  generated HTML.

### Tables: one page, column headings only in bold

Keep every table together with its caption and column headings on one page. The
shared MAGE print projection converts native longtables into table floats (or
unbreakable blocks within insets);
the PDF structure gate rejects tables whose marked content spans pages. If a
table exceeds the available page height, revise its geometry or divide its content
into separately captioned, meaningful tables. Do not shrink text indiscriminately.
Use bold for column headings, not body cells or first-column row labels. Native
sources and HTML/EPUB projections follow the same emphasis policy.

### Chapter 4 map: generated SVG and TikZ

`tools/mage_practice_map.py` renders both editions from
`book/data/mage-practice-map.json`. The data stores stable section identities and
topic summaries, never copied section titles or numbers. Titles resolve from the
canonical native manuscript through `book/latex/native-sources.json`; numbers
resolve through `book-models/chapter_identity_declared.json`. `mage_latex.py sync`
regenerates the drawings; `sync --check` rejects stale output. Edit the data or
generator rather than either generated drawing. Keep the caption in the manuscript.

The native projection check also regenerates chapter-map geometry. Install
`python3 -m pip install -r book/requirements-projections.txt` before running
`python3 tools/mage_latex.py sync --check`; this includes the font-metric
reader used to wrap map labels. CI installs this prerequisite before every
projection consumer and runs the map regeneration tests at that boundary.

### Canonical definition boxes

Use a Definition box at the substantive introduction of a central recurring concept,
not at every mention or for every technical term. Keep the defining statement brief
and retain its examples and qualifications in the surrounding main text. These boxes
are part of the main argument, not optional Deep Dives. The Modeling and Alignment
Principles retain their existing emphasis within Key Ideas.

Author in the canonical native manuscript using `bookbox` with kind `Definition`,
a descriptive title, and a stable `definition-...` label. Precede it with
`% <!-- box-family: definition -->` and `% mage-box-prefix: Definition —` so the
web and EPUB projections preserve the same semantic category. PDF, HTML, and EPUB
use black text and rules on pale gray; short definitions remain together on a page.

Definition headings use one line: **DEFINITION** followed by horizontal space and
the term, matching inset headings. Do not stack the label above the term.

### Monochrome PDF interior

Physical page 1 (the cover) is the only color exception. The MAGE print palette
uses neutral black/gray on white; all box families share a light gray fill.
Cross-references are black italics; numeric citations and URLs remain black and
clickable. The web edition retains its separate palette.

`tools/pdf_monochrome.py` is a blocking gate in full-book verification and in
standalone PDF builds, including cached artifacts. It renders every interior
page in RGB at 144 dpi, including visible annotations, and rejects any pixel
whose channels differ by more than two 8-bit levels. This narrow rounding allowance
accounts for MuPDF color management of grayscale transparency groups in the CI
TeX output; a three-level tint fails, as do colored text, vectors, images, and
annotations. ICC handling remains enabled, and there is no colored-pixel quota.
Failures report physical page numbers and locations. This checks the assembled
result, including embedded artwork, rather than trusting source color names.
`tools/test_pdf_monochrome.py` exercises a colored cover, neutral interiors, and
negative controls for colored text, vectors, raster images, and annotations.

### Local print flow

Use `% <!-- print-keep-with-next: N -->` in native sources to reserve 2–20 baseline lines for a heading and its opening, a paragraph, or a compact inset. Use `% <!-- print-flush-floats -->` before a new discussion when preceding figures or tables must appear first. These directives remain inert comments in HTML and EPUB; the native PDF projector applies the layout rules without changing the reading or tagging sequence.
