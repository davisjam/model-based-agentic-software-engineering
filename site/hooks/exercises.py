"""MkDocs build hook — render a unit's Exercises section and resolve its inline exercise pointers.

Exercises are declared in front matter as {title, slug, about}. Their position supplies the number;
{exercise:<slug>} links to the corresponding heading. Each heading appears in the page's own table
of contents. The course-wide left navigation lists pages only; it does not repeat exercises.

This hook follows labs and precedes materials and readings in site/mkdocs.yml, establishing the
order of the appended sections. An absent manifest produces no section; undeclared pointer slugs
fail the build. The manifest and rendering checks live in tests/course.py.
"""
from __future__ import annotations
import re

from _common import manifest

#: `{exercise:<slug>}` — an inline pointer to an exercise declared on the SAME page.
_EXERCISE_TOKEN = re.compile(r"\{exercise:([a-z0-9][a-z0-9-]*)\}")

#: The manifest's fields. The number is absent on purpose: position carries it.
FIELDS = ("title", "slug", "about")


def anchor(slug: str) -> str:
    """The authored id of an exercise's section heading."""
    return f"exercise-{slug}"


def exercises_of(meta: dict, where: str) -> "list[dict]":
    """The `exercises:` manifest as a validated list of `{title, slug, about}` mappings; [] when absent."""
    return manifest(meta, "exercises", FIELDS, where,
                    "an exercise declares its title, a slug that names its anchor, and what the student "
                    "is given, produces, and is meant to learn")


def _exercises_section(exercises: "list[dict]") -> str:
    """The appended markdown. An empty manifest yields the empty string — no heading, no blank section.

    The level earns itself: an `###` puts each exercise in the page's table of contents, which makes the exercises discoverable, and the authored `{#exercise-<slug>}` anchor means the inline token resolves
    without reimplementing the toc extension's slugifier."""
    if not exercises:
        return ""
    out = ["", "## Exercises", ""]
    for n, ex in enumerate(exercises, start=1):
        out += [f"### Exercise {n} — {ex['title']} {{#{anchor(ex['slug'])}}}", "", ex["about"], ""]
    return "\n".join(out)


def _resolve_tokens(markdown: str, exercises: "list[dict]", where: str) -> str:
    """Expand every `{exercise:<slug>}` pointer to a link to that exercise's entry on this page."""
    if "{exercise:" not in markdown:
        return markdown
    numbers = {ex["slug"]: n for n, ex in enumerate(exercises, start=1)}

    def repl(m: "re.Match") -> str:
        slug = m.group(1)
        n = numbers.get(slug)
        if n is None:
            declared = ", ".join(numbers) or "none"
            raise ValueError(f"exercises: {where}: {{exercise:{slug}}} names no exercise in this page's "
                             f"`exercises:` front matter (declared: {declared}) — a pointer resolves "
                             f"within its own unit")
        return f"[Exercise {n}](#{anchor(slug)})"
    return _EXERCISE_TOKEN.sub(repl, markdown)


def on_page_markdown(markdown: str, *, page, config, files):
    where = page.file.src_uri
    exercises = exercises_of(page.meta, where)
    return _resolve_tokens(markdown, exercises, where) + _exercises_section(exercises)
