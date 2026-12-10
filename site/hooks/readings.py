"""MkDocs build hook — readings as a property of each module, plus an auto-generated Reading Guide.

A reading has pedagogical meaning in relation to the material it supports, so readings live on the
lecture/module page (Act → Module → {readings, slides}) rather than in a parallel readings/ hierarchy.
Front-matter shape:

    readings:
      groups:
        - heading: "Process models"
          items:
            - cite: royce1970
              annotation: "Compare the feedback paths with your project's uncertainties."
              # Optional target overrides the bibliography title/link for a specific excerpt.
              target: "[Assigned chapter](https://publisher.example/chapter)"

A reading may cite a MAGE book section with a `{mage:N.M}` token (e.g. `{mage:7.1} Davis, 2026. …`); the
token expands at build time to `[MAGE §N.M, "<chapter title>."](<book url>)`, with the title and URL read
from the book source — so a MAGE reference is a reference, never a hand-typed title that can drift. The
token resolves in **page body prose too**, not only in `readings:` front matter: a lander that cites a
book section mid-argument writes the same token and gets the same drift-proof link. (Before this, a body
token shipped literally as `{mage:5.1}`, because the resolver only ran over reading items.)

Two renderings:
- On any page that declares `readings:`, append a **Readings** section with subject headings and bulleted entries.
- A `<!-- READING-GUIDE -->` marker (on the Calendar) is replaced with an auto-generated
  Module | Readings table, aggregated from every module's front matter — so an
  adopter can see what to assign from the book without readings competing with lectures as the backbone.
"""
from __future__ import annotations
import functools
import glob
import json
import os
import re

from _common import MODULE_RE, front_matter

_GUIDE_MARKER = "<!-- READING-GUIDE -->"

#: Reduce a markdown link to its text. The Reading Guide aggregates module readings onto the Calendar page;
#: a module-relative link (e.g. a hosted PDF under `materials/`) would not resolve from there, so the
#: summary table shows plain text and readers follow the live links on the module page itself.
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def _strip_links(s: str) -> str:
    return _MD_LINK_RE.sub(r"\1", s)

# ── MAGE book references (SSOT) ──────────────────────────────────────────────────────────────────────
# A reading cites a MAGE book section as `{mage:7.1}` rather than a hand-typed link. Its title and URL are
# RESOLVED at build time from the book itself — the chapter's `<!-- chapter-title: -->` marker and its file
# slug — so a reference can never drift from the book (the "wrong title baked in" bug). The published base
# URL comes from book-models/repo-metadata.json (pages_url), the same SSOT the book build uses.
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_BOOK_DIR = os.path.join(_REPO_ROOT, "book")
_MAGE_TOKEN = re.compile(r"\{mage:(\d+(?:\.\d+)?)\}")


@functools.lru_cache(maxsize=1)
def _book_base_url() -> str:
    path = os.path.join(_REPO_ROOT, "book-models", "repo-metadata.json")
    pages = json.load(open(path, encoding="utf-8"))["pages_url"].rstrip("/")
    return f"{pages}/book/mage-book/"


@functools.lru_cache(maxsize=1)
def _mage_index() -> dict:
    """Map a book section number ("7.1") to (chapter_title, page_slug), read from the book source — the
    single source of truth for both a reference's title and its URL."""
    idx: dict = {}
    for f in glob.glob(os.path.join(_BOOK_DIR, "part*", "*.md")):
        base = os.path.basename(f)
        m = re.match(r"(\d+(?:\.\d+)?)-(.+)\.md$", base)
        if not m:
            continue
        num, slug = m.group(1), base[:-3]  # filename stem == published HTML slug
        try:
            text = open(f, encoding="utf-8").read()
        except OSError:
            continue
        tm = re.search(r"<!--\s*chapter-title:\s*(.+?)\s*-->", text)
        if tm:
            idx[num] = (tm.group(1).strip(), slug)
    return idx


def _resolve_mage(text: str) -> str:
    """Replace every `{mage:N.M}` token with a link to that book section, titled + located from the book."""
    def repl(m: "re.Match") -> str:
        num = m.group(1)
        entry = _mage_index().get(num)
        if entry is None:
            raise ValueError(f"readings: unknown MAGE section {{mage:{num}}} — no book/part*/{num}-*.md "
                             f"carries a chapter-title. Fix the reference or the book.")
        title, slug = entry
        return f'[MAGE §{num}, "{title}."]({_book_base_url()}{slug}.html)'
    return _MAGE_TOKEN.sub(repl, text)


# ── Full citations (SSOT) ────────────────────────────────────────────────────────────────────────────
# A reading's trailing "Full citation: …" sentence is PROJECTED, never authored. The lander references a
# work by its cite key in book/references.bib — the repo's one citation backend — and this hook renders
# the Chicago note string from book/data/citations.json, the artifact render_citations.py projects
# through the single Typst/Hayagriva engine the book's two surfaces already consume. So a bibliographic
# fact lives in one record; fixing a wrong year is one .bib edit, not a hunt through prose copies.
_CITATIONS_PATH = os.path.join(_REPO_ROOT, "book", "data", "citations.json")


@functools.lru_cache(maxsize=1)
def _citations() -> dict:
    return json.load(open(_CITATIONS_PATH, encoding="utf-8"))["citations"]


def _reading_entry(item) -> dict:
    if not isinstance(item, dict) or not str(item.get("cite") or "").strip():
        raise ValueError(f"readings: expected a {{cite, annotation[, locator, target]}} mapping: {item!r}")
    key = str(item["cite"]).strip()
    entry = _citations().get(key)
    if entry is None:
        raise ValueError(f"readings: cite key {key!r} not in book/data/citations.json — add it to "
                         "book/references.bib and run python3 book/render_citations.py")
    return entry


def _reading_target(item) -> str:
    entry = _reading_entry(item)
    if item.get("target"):
        return _resolve_mage(str(item["target"]).strip())
    csl = entry["csl"]
    title = csl["title"]
    locator = str(item.get("locator") or "").strip()
    if locator:
        title += f", {locator}"
    url = csl.get("url") or (f'https://doi.org/{csl["doi"]}' if csl.get("doi") else "")
    if not url:
        raise ValueError(f"readings: {item['cite']!r} needs a source URL or DOI")
    title = title.replace("[", r"\[").replace("]", r"\]")
    return f"[{title}]({url})"


def _render_reading(item) -> str:
    """Target first; short guidance and a projected citation each get their own paragraph."""
    entry = _reading_entry(item)
    citation = entry["note_html"].strip()
    locator = str(item.get("locator") or "").strip()
    if locator:
        base = citation[:-1].rstrip() if citation.endswith(".") else citation
        tail = f'{locator[:-1]}."' if locator.endswith('"') else f"{locator}."
        citation = f"{base}, {tail}"
    annotation = _resolve_mage(str(item.get("annotation") or "").strip())
    if not annotation:
        raise ValueError(f"readings: {item['cite']!r} needs a short annotation")
    return (f"*{_reading_target(item)}*\n\n"
            f"**Why read this:** {annotation}\n\n"
            f'**Full citation:** {citation}\n{{: .reading-citation}}')


def _readings_section(readings: dict) -> str:
    groups = readings.get("groups") or []
    if readings.get("before") or readings.get("optional"):
        raise ValueError("readings: organize entries into subject-named groups, not priority tiers")
    if not groups:
        return ""
    out = ["", '<div class="course-readings" markdown="1">', "", "## Readings", ""]
    for group in groups:
        heading = (group.get("heading") or "").strip()
        if heading:
            out += [f"### {heading}", ""]
        for item in group.get("items") or []:
            out += ["- " + _render_reading(item).replace("\n", "\n    "), ""]
        if group.get("note"):
            out += [_resolve_mage(group["note"].strip()), ""]
    out += ["</div>", ""]
    return "\n".join(out)


def _reading_guide(files) -> str:
    rows = []
    for f in sorted(files, key=lambda x: x.src_uri):
        if not MODULE_RE.match(f.src_uri):
            continue
        fm = front_matter(f.abs_src_path)
        title = str(fm.get("title") or f.src_uri)
        readings = fm.get("readings") or {}
        # Preserve every source without imposing priority tiers on reading choices.
        items = list(readings.get("before") or [])
        for group in readings.get("groups") or []:
            items += group.get("items") or []
        items += readings.get("optional") or []
        choices = " · ".join(_strip_links(_reading_target(r)).replace("|", r"\|") for r in items) or "—"
        rows.append(f"| {title} | {choices} |")
    if not rows:
        return "_No readings assigned yet._"
    return "| Module | Readings |\n|---|---|\n" + "\n".join(rows)


def on_page_markdown(markdown: str, *, page, config, files):
    # Body prose may cite a book section with the same `{mage:N.M}` token the readings use, so resolve the
    # page first. An unknown section raises, matching the readings path: a rotted reference stops the build.
    md = _resolve_mage(markdown)
    readings = (page.meta or {}).get("readings")
    if isinstance(readings, dict):
        md = md + _readings_section(readings)
    if _GUIDE_MARKER in md:
        md = md.replace(_GUIDE_MARKER, _reading_guide(files))
    return md
