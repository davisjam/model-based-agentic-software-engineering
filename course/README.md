# Teach with MAGE — course companion

This directory is the **authoritative, version-controlled source** for the "Teach with MAGE" course
companion. The public site at `/teach/` is *generated from these files* (MkDocs Material) — there is no
parallel copy of any material. Edit here; the site follows.

- **Content license:** the teaching materials in `course/` are **CC BY 4.0** (attribution to James C. Davis
  and Steve France) — see [`LICENSE`](LICENSE). This is separate from the repository's MIT software license.
- **Site config:** `../site/mkdocs.yml` (+ `../site/hooks/`). **Deployment:** the repo's Pages workflow
  builds this into `_site/teach`.

## The organizing idea: curriculum vs. reference course

The site separates the **reusable curriculum** from **one demonstrated way to teach it**:

- **Curriculum** — the materials and their *intellectual* structure, independent of any calendar:
  `lectures/` (organized **Act → module**), `project/`, and `assessment/`. A "module" is the reusable
  instructional unit — not a "week." An adopter takes the modules they need, in whatever order and schedule
  suits their course.
- **Example course** — `reference-course/`: the specific Purdue Fall-2026 instantiation (ECE 30861). Its
  `calendar.md` maps the curriculum onto a real 16-week semester; `syllabus.md` is the authoritative course
  document.

This is why lecture files are named by **topic** (`01-engineering-and-genai.md`), not by week — "Week 03"
means nothing to an adopter whose semester differs; the topic does.

## Layout

```
course/
  index.md                       # home — "Teach with MAGE"
  reference-course/              # the Purdue Fall-2026 instantiation
    index.md                     # Overview (+ intended audience)
    syllabus.md                  # authoritative course document
    calendar.md                  # week → topic map + the auto-generated Reading Guide
    materials/                   # reference-course decks (e.g. the syllabus slides)
  lectures/                      # the reusable curriculum
    index.md                     # curriculum overview
    act-1-foundations/
      .pages                     # nav title + module order
      01-engineering-and-genai.md
      02-software-process.md
      03-software-engineering-teamwork.md
      materials/                 # the module decks
  project/                       # Overview, phase-*.md, candidate-projects.md
  assessment/                    # project-assessment.md, oral-exams.md (Assessment section)
  stylesheets/purdue.css         # Purdue-gold bottom rule (per-property override on the shared web-theme)
  assets/wizard-hat.svg          # favicon (the wizard-hat identity)
```

The nav follows the tree (the `awesome-pages` plugin), so **adding a Markdown file adds a page** — you never
edit `mkdocs.yml` for routine additions. A directory's `.pages` file sets its nav title and (optionally) the
order of its children. Instructor Resources and Downloads are intentionally not present in this release.

The left navigation lists course pages. Individual labs and exercises appear in each page's own
table of contents, alongside its other sections, rather than repeating in the course navigation.

## Local preview

The teaching site uses a small pinned toolchain, separate from the stdlib-only `catalog.py`:

```bash
python3 -m venv site/.venv
site/.venv/bin/pip install -r site/requirements.txt
site/.venv/bin/mkdocs serve -f site/mkdocs.yml                          # live preview
site/.venv/bin/mkdocs build --strict -f site/mkdocs.yml -d /tmp/teach   # one-off strict build
```

`--strict` fails on any broken internal link or nav reference — run it before pushing.

## Authoring a module

Each module is its own **directory** — the filesystem mirrors the curriculum (Act → Module → its
materials), so a module is a self-contained teaching unit you can lift whole:

```
lectures/act-1-foundations/
  index.md                      # the Act landing page
  02-software-process/
    index.md                    # the module page
    slides/                     # editable presentation sources (created when slides arrive)
    readings/                   # locally distributed readings (created when readings arrive)
```

Do not create empty `slides/`/`readings/` dirs; add them as materials arrive. `readings/` means "reading
artifacts we actually distribute" — a module's `index.md` may instead cite externally hosted readings.

A module page carries YAML front matter and a short body. The build hooks (`../site/hooks/`) render the
Materials and Readings sections from front matter, so keep it filled in:

```yaml
---
title: Process                   # nav label = the topic (no "week")
status: ready                    # placeholder | draft | ready
materials:
  - title: Lecture slides
    src: slides/1-2-SEProcessesAndMethodologies.pptx
    pdf: slides/1-2-SEProcessesAndMethodologies.pdf   # optional rendered PDF
readings:
  groups:
    - heading: Engineering activities and process
      items:
        - cite: davis2026mage
          locator: '§1.1'
          target: '{mage:1.1}'
          annotation: 'Distinguish engineering activities from the process that organizes them. Compare that distinction with the process used in your project.'
---

**Premise.** *A one-sentence thesis for the module, in italics.*

A short framing paragraph: what the module is about and why the choice it studies is an engineering choice.

## A model for <the choice this module studies>

This module develops a model for reasoning about that choice … :

- **Named dimension or level.** The claim, then its explanation. (For a module whose axes are questions, lead each bullet with the *italic question* instead of a bold label.)

## GenAI and <the module's system>

How commodity intelligence shifts the module's economics — stated as a genuine, often ambiguous, change rather than a slogan.
```

The module-description shape is **not** a matter of taste: it is a schema —
[`module-schema.json`](module-schema.json) — that the test suite enforces on every
`status: ready` module page (`tests/course.py`, run at every push and in CI). The block above is the
schema made concrete; the schema is the source of truth. Change a rule there, not here.

- **Materials** (`materials:`) — teaching materials are a **mix of formats** (PowerPoint, Typst, Markdown);
  the site never renders a deck into a page. Each entry has an editable-source `src` (offered as a download)
  and an optional rendered `pdf`. Files live in the module's `slides/` subfolder. A referenced file that
  isn't committed yet renders as *"(coming soon)"* — it never breaks the strict build, and the link appears
  once you add the file. (Rendering source → PDF is optional: Typst via the book's `typst compile`;
  PowerPoint via `soffice --convert-to pdf`.) Committed `.pptx` are validated at commit time — OOXML
  schema (OpenXmlValidator) + OPC part coverage via `tools/pptx_validate.py` — so a deck PowerPoint
  would report as *needing repair* is refused by the pre-commit hook.
- **Readings** (`readings:`) — readings are a **property of the module** they support (`readings.groups`, organized by subject), not a parallel hierarchy. The hook renders subject headings and bulleted entries: an italic linked target, a concise **Why read this:** paragraph, and a separate smaller **Full citation:** paragraph. `cite` selects the bibliography record; `locator` identifies the assigned scope; optional `target` supplies a direct chapter link or MAGE section token. The Calendar summarizes targets; full annotations and citations remain on module pages. See [reading-annotation-style.md](reading-annotation-style.md).
- **Sessions** (`sessions:`) — most modules occupy one class session and omit this key. A module that
  spans several sessions declares their titles as a block list — the exact strings the calendar's
  `{module:…}` tokens use — so each session token links to the one module page:

  ```yaml
  sessions:
    - "Modeling: Purposeful Reduction"
    - "Modeling: Degrees of Semantic Commitment"
  ```

  The session *count* is never written down separately: it is the length of this list, and the test
  suite enforces parity with the calendar (each declared session title appears exactly once as a
  calendar token). The module description's **prose budget scales with the session count** — the band is
  schema data ([`module-schema.json`](module-schema.json) `sessions.per_session_prose_word_band`),
  checked (audit-only for now) by `tests/course.py`:

  | sessions | prose-word band |
  |---|---|
  | 1 | 750–1,000 |
  | 2 | 1,500–2,000 |

  "Prose words" = everything after the front matter, whitespace-split (`len(body.split())`).
- **Module description** — the body opens with a `**Premise.**` line (a one-sentence thesis, in italics),
  then a short framing paragraph, a `## A model …` section whose bullets carry the dimensions or levels
  the module teaches (bold statement lead-ins, or *italic* lead-ins where the axes are questions), and a
  closing `## GenAI …` section on how commodity intelligence shifts that system. The shape is enforced by
  [`module-schema.json`](module-schema.json) (see above) — the schema, not this paragraph, is the source
  of truth. A module still in outline may carry a single compact `**Concepts.** …` line (`status:` below
  `ready`) until its description is written.

### The Reading Guide

The Calendar carries a `<!-- READING-GUIDE -->` marker that the readings hook replaces with an
**auto-generated** reading table, aggregated from every module's
`readings:` front matter — the "what do I assign from the book" overview for adopters. It stays in sync
automatically; you never hand-maintain it.

## Building the course bundle

```bash
python3 tools/build_course_bundle.py --term fall-2026      # → dist/mage-course-fall-2026.zip
python3 tools/build_course_bundle.py --dry-run             # print the plan only
```

The bundle packages the whole `course/` tree + the content `LICENSE` + a manifest. `dist/` is gitignored —
the archive is created on demand and attached to a release, never committed.

## Publishing / versioning a release

1. Verify content; run `mkdocs build --strict` and the repo's `catalog_tests.py` (link + a11y + validity
   gates).
2. Build the bundle: `python3 tools/build_course_bundle.py --term <term>`.
3. Tag the release (`git tag course-fall-2026 && git push --tags`) and attach the zip to the GitHub
   release. (Release automation is documented here; a release is **not** published automatically.)
