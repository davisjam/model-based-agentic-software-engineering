# Reading annotation style

Use this convention throughout Teach with MAGE, including lecture, act, and project pages.
The binding rules are summarized in [AGENTS.md](AGENTS.md).

## Presentation

Keep readings in bulleted lists grouped by subject. The page title is H1, Readings is H2,
and subject groups are H3. A reading title is normal body-size italic text, not another heading.
Each bullet contains three paragraphs:

1. An italic linked title identifying the assigned work and scope.
2. **Why read this:** a concise explanation of its contribution and the student's focus.
3. **Full citation:** the bibliography-generated citation, in smaller, quieter text. The label
   begins the citation paragraph; the paragraph may wrap naturally, especially on phones.

Write `cite`, `annotation`, and an optional `locator` in front matter. Use `target` when a
specific chapter, multiple sections, or a direct reading URL is more useful than the bibliography's
work-level title and URL. MAGE section targets use `{mage:N.M}` so titles and links stay synchronized.
Full citations come from `book/references.bib` through `book/data/citations.json`.

## Concise annotations

Usually one to three sentences suffice. State the source's useful contribution, then identify a
question, distinction, or example worth attending to. About 30–70 words is a useful range, not a
quota. Preserve effective shorter annotations. Do not summarize every topic in the source or
repeat the lecture. Longer instructions belong in an exercise, not the reading annotation.

Vary the intellectual action and sentence structure. Do not begin every item with “Read this for”
or end every item with a question. Questions should be specific and answerable from the source.
Use the instructor's declarative, concrete voice rather than promotional descriptions.

Organize choices by subject, not required/optional/recommended tiers. A reading should offer an
independent perspective, a method, or a worked example; its appearance on a slide is not sufficient.

## Sources and scope

Prefer official chapter pages, publisher pages, DOI landing pages, and legitimate author-hosted or
institutional open-access versions. Link to paid books through publishers or authorized access;
do not distribute copyrighted extracts or seek unauthorized scans. An edition's assigned chapter
numbers must agree with the citation. Do not invent page ranges or source metadata.

Keep full-work URLs and DOIs in the bibliography. Use `target` for an assigned excerpt's direct URL.
For choices among several web pages, link each named page individually. Preserve useful scope
instructions, such as choosing three Azure patterns, while shortening the explanation around them.

## Verification

Check all affected pages for target-first bullets, subject heading hierarchy, concise annotations,
and separate citations. Verify source identity as well as URL response: a successful redirect to a
publisher homepage is not a valid reading target. Check exact locators against the assigned source.
Build the site in strict mode and inspect desktop and phone widths for wrapping and overflow.
The calendar guide should summarize reading targets and link to the module for full details.
