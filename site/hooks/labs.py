"""MkDocs build hook — render a unit's Labs section and resolve its inline lab pointers.

Labs are declared in front matter as {title, slug, about}. Their position supplies the number;
{lab:<slug>} links to the corresponding heading. Each heading appears in the page's own table of
contents, and its entry links to the instrument under course/interactive/<slug>/index.html.
The course-wide left navigation lists pages only; it does not repeat individual labs.

This hook precedes exercises, materials, and readings in site/mkdocs.yml, establishing the order
of the appended sections. Missing instruments or undeclared pointer slugs fail the build.
"""
from __future__ import annotations
import os
import re

from _common import manifest

#: The served directory holding the instruments, relative to docs_dir. One spelling, consumed by both
#: renderings, so the published `/teach/interactive/<slug>/` URL cannot drift between them.
INTERACTIVE_DIR = "interactive"

#: `{lab:<slug>}` — an inline pointer to a lab declared on the SAME page.
_LAB_TOKEN = re.compile(r"\{lab:([a-z0-9][a-z0-9-]*)\}")


def anchor(slug: str) -> str:
    """The authored id of a lab's section heading."""
    return f"lab-{slug}"


def labs_of(meta: dict, where: str) -> "list[dict]":
    """The `labs:` manifest as a validated list of `{title, slug, about}` mappings; [] when absent."""
    return manifest(meta, "labs", ("title", "slug", "about"), where,
                    f"a lab declares its title, its course/{INTERACTIVE_DIR}/<slug>/ directory, and "
                    f"what the student does and what it shows")


def _instrument_src(docs_dir: str, slug: str) -> str:
    return os.path.join(docs_dir, INTERACTIVE_DIR, slug, "index.html")


def _require_instrument(docs_dir: str, slug: str, where: str) -> None:
    if not os.path.isfile(_instrument_src(docs_dir, slug)):
        raise ValueError(f"labs: {where}: no instrument at {INTERACTIVE_DIR}/{slug}/index.html — fix the "
                         f"slug, or add the instrument before declaring the lab")


def _labs_section(labs: "list[dict]", page_dir: str, docs_dir: str) -> str:
    out = ["", "## Labs", ""]
    for n, lab in enumerate(labs, start=1):
        href = os.path.relpath(_instrument_src(docs_dir, lab["slug"]), page_dir)
        out += [f"### Lab {n} — {lab['title']} {{#{anchor(lab['slug'])}}}", "",
                lab["about"], "", f"[Open the lab]({href})", ""]
    return "\n".join(out)


def _resolve_tokens(markdown: str, labs: "list[dict]", where: str) -> str:
    """Expand every `{lab:<slug>}` pointer to a link to that lab's entry on this page."""
    if "{lab:" not in markdown:
        return markdown
    numbers = {lab["slug"]: n for n, lab in enumerate(labs, start=1)}

    def repl(m: "re.Match") -> str:
        slug = m.group(1)
        n = numbers.get(slug)
        if n is None:
            declared = ", ".join(numbers) or "none"
            raise ValueError(f"labs: {where}: {{lab:{slug}}} names no lab in this page's `labs:` front "
                             f"matter (declared: {declared}) — a pointer resolves within its own unit")
        return f"[Lab {n}](#{anchor(slug)})"
    return _LAB_TOKEN.sub(repl, markdown)


def on_page_markdown(markdown: str, *, page, config, files):
    where = page.file.src_uri
    docs_dir = config["docs_dir"]
    labs = labs_of(page.meta, where)
    for lab in labs:
        _require_instrument(docs_dir, lab["slug"], where)
    md = _resolve_tokens(markdown, labs, where)
    if not labs:
        return md
    return md + _labs_section(labs, os.path.dirname(page.file.abs_src_path), docs_dir)
