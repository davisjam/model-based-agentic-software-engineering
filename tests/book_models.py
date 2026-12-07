"""Drift checks for the book's typed 4+1 view-models (`book-models/`).

The book preaches (Part 3) that every view is a typed model held equal to the source by a build-time drift
check — derived, never snapshotted. This module dogfoods that on the book itself: it re-derives each
view-model from the book via `book-models/` (over `book_ir`) and fails on divergence.

CURRENTLY IMPLEMENTED:

OUTLINE view (the PoC; DESIGN §2.1):
  - O1 (drift): the materialized `book-models/outline.json` equals a fresh derivation from the book. A
    heading added / removed / renumbered / re-anchored without regenerating the artifact is a finding.
  - O2/O3/O4 (invariants): every section has a topic sentence; section ids are unique per chapter; heading
    nesting is well-formed. Walked by `outline_model.invariant_findings`.

OUTCOMES view (DESIGN §2.6):
  - drift: `book-models/outcomes.json` equals a fresh derivation (declared outcomes + derived candidates).
  - U1–U7 (coverage / honesty): each outcome has a PRIMARY unit (chiefly teaches it — drives coverage) plus
    elaborative SECONDARY units (reinforce it — do NOT drive coverage). Primary drives coverage: every
    chapter / Part / the book must be the PRIMARY of ≥1 outcome (an elaborative-only unit is still a GAP);
    every primary/secondary unit resolves; every verb is in the taxonomy; every provenance tag (derived |
    declared | gap-recommended) cites its grounding. Walked by `outcomes_model.coverage_findings`. The
    no-primary-section list (`section_gap_findings`) is the author's fill worklist — informational, not gated.

REVERSE INDEX (the drift layer's substrate; DESIGN §8):
  - freshness: `book-models/reverse_index.json` equals a fresh inversion of the built views' forward refs.
  - structural: every view->md reference resolves against the current source (no dangling section id /
    chapter / part / concept / label). One walk over the inverted edges. Walked by
    `reverse_index.structural_findings`. This is the STRUCTURAL + FRESHNESS half of the two-kind drift
    split — mechanical, a lint; the SEMANTIC half is a review-gate agent audit (DESIGN §8), not here.

LANDS AUDIT-ONLY (repo rule-#55 discipline). The book carries deliberate draft gaps, and the outline seed
surfaces 2 real O2 findings today; landing this blocking-red would break the gate. So it registers
`audit_only=True` in catalog_tests.py, reports its findings, and never contributes to the fail count. A
follow-up promotes it to blocking once the O2 findings are drained (a topic sentence added to the two
sections, or the check refined to accept an epigraph/list-led section). This mirrors exactly how the
concept model's L1–L3 landed (audit-only → drain → gate).
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile

from tests.common import FAIL, PASS, ROOT, SKIP, rel

_BOOK_MODELS = os.path.join(ROOT, "book-models")
if _BOOK_MODELS not in sys.path:
    sys.path.insert(0, _BOOK_MODELS)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pruned_walk  # noqa: E402 — the shared pruning walk; `tools/` is a flat script directory


def _load_handbook_lint():
    """Import the SE Handbook's structural linter (`handbook/scripts/lint.py`) as a module, with its
    script dir on `sys.path` so its `import _common` resolves. Loaded under a distinct name so it never
    shadows another `lint` module in the suite. Import-time is side-effect-free (it only compiles the
    hardcoded-number patterns; no build/subprocess runs until `main()`)."""
    import importlib.util
    hb_scripts = os.path.join(ROOT, "handbook", "scripts")
    if hb_scripts not in sys.path:
        sys.path.insert(0, hb_scripts)
    spec = importlib.util.spec_from_file_location("handbook_lint", os.path.join(hb_scripts, "lint.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["handbook_lint"] = mod
    spec.loader.exec_module(mod)
    return mod


def check_hardcoded_ref_parity():
    """Cross-book PARITY corpus (the shared join for the two books' hardcoded-reference bans). The SE
    Handbook and the MAGE book keep SEPARATE lints — the Handbook scans its Pandoc AST, the MAGE book
    scans text over a different tree's fence/comment conventions — but they must ban the SAME literal
    cross-reference FAMILIES: a chapter word, a chapter abbreviation, a section word, and the section
    glyph. This test holds that join WITHOUT merging the lints: one representative literal of each shared
    family must be rejected by BOTH books' patterns. Adding a family to one ban but not the other, or
    weakening a pattern so it stops catching a family, fails here — the drift alarm the design calls for.

    Figure/Table forms are deliberately NOT shared and so are absent from the corpus: the MAGE book bans
    only a section-relative `Figure N-N` locator, while the Handbook bans a bare `Figure N`."""
    import lint_no_hardcoded_ref as mage  # noqa: E402 — path set above; the MAGE-book hardcoded-ref lint
    hb = _load_handbook_lint()
    # One representative literal per SHARED family; each must be rejected by BOTH books.
    corpus = [
        "Chapter 4",         # chapter word, singular
        "Chapters 2 and 3",  # chapter word, plural span
        "Ch. 3",             # chapter abbreviation
        "Chs. 2",            # chapter abbreviation, plural
        "Section 2",         # section word
        "Sect. 4",           # section abbreviation
        "§6.3",              # section glyph
        "§§7.1",             # section glyph, doubled
    ]

    def mage_rejects(s: str) -> bool:
        return any(pat.search(s) for _name, pat, _remedy in mage._PATTERNS)

    def handbook_rejects(s: str) -> bool:
        return bool(hb.HARDCODED_NUM.search(s) or hb.SECTION_GLYPH.search(s))

    issues: list[str] = []
    for s in corpus:
        if not mage_rejects(s):
            issues.append(f"MAGE lint (lint_no_hardcoded_ref._PATTERNS) does NOT reject {s!r} — the two "
                          "books' hardcoded-ref bans have drifted; add the family to both")
        if not handbook_rejects(s):
            issues.append(f"Handbook lint (handbook/scripts/lint.py HARDCODED_NUM/SECTION_GLYPH) does NOT "
                          f"reject {s!r} — the two books' hardcoded-ref bans have drifted; add the family to both")
    return (FAIL if issues else PASS), issues


def check_figure_path_geometry():
    """The figure-edge geometry parser reads SVG path COMMANDS, never raw number positions.

    THE DEFECT CLASS THIS PINS. `H` and `V` carry ONE coordinate, and an arc's leading five parameters are
    radii / rotation / flags rather than a coordinate. Code that pairs a path's raw numbers positionally
    therefore desynchronizes: for `M 100 200 V 400 H 300` the drawn endpoint is (300, 400), but the last
    two numbers read (400, 300) — x and y transposed. The dangling-edge sensor and the should-be-orthogonal
    sensor that imports it both take endpoints and end-travel from this parser, so the transposition
    surfaced as bogus "floats N px outside" and "head skims" findings against correctly drawn ORTHOGONAL
    elbows — the lint penalizing the very house style the drawing guidance asks authors for.

    PARITY MAKES THE BUG INTERMITTENT, so one passing figure proves nothing: a path carrying an even
    number of odd-arity commands comes out accidentally right. Hence a corpus, and hence the second
    assertion below — each H/V row must also prove that positional pairing gets it WRONG, so a corpus that
    the broken code would have passed cannot masquerade as a pin.

    Curve and arc rows guard the other direction: routing the line commands through the parser must not
    regress the cubic ends (`endpoint - near control point` is the `orient="auto"` tangent), and an end
    whose direction is undeterminable — an arc, a zero-length final segment — must come back None so the
    caller leaves it unjudged rather than acting on a guess."""
    import lint_figure_dangling_edge as led  # noqa: E402 — path set above; the figure-edge geometry sensor

    # Each row is hand-walked from the path data. `naive_wrong` marks the rows whose whole job is to catch
    # positional pairing; the assertion below proves each of them actually does.
    # (d, endpoints, end-travel, start-travel, naive_wrong)
    corpus = [
        # M(100,200) -V-> (100,400) -H-> (300,400). Naive last-two-numbers reads (400,300): transposed.
        ("M 100 200 V 400 H 300", ((100, 200), (300, 400)), (200, 0), (0, -200), True),
        # a real book figure: M(770,574) -H-> (826,574) -V-> (826,90) -H-> (772,90). Naive reads (90,772).
        ("M770 574 H826 V90 H772", ((770, 574), (772, 90)), (-54, 0), (-56, 0), True),
        # relative: m(10,10) -l-> (15,15) -h-> (20,15). Naive reads (5,5) — the raw offsets, not a point.
        ("m10,10 l5,5 h5", ((10, 10), (20, 15)), (5, 0), (-5, -5), True),
        # cubic: the tangent-setting neighbour is the near CONTROL point, so end-travel is (20,20)-(20,10).
        ("M0,0 C10,0 20,10 20,20", ((0, 0), (20, 20)), (0, 10), (-10, 0), False),
        ("M10,20 L30,40", ((10, 20), (30, 40)), (20, 20), (-20, -20), False),
        # arc: `38 38 0 0 1` are radii/rotation/flags. The endpoint survives naive pairing, but the travel
        # does not — naive reads (93.1, 73.2) out of a flag and a rotation. Neither end's tangent follows
        # from the point list (the chord is not the tangent), so BOTH ends come back None, not guessed.
        ("M64,26 A38 38 0 0 1 93.1,74.2", ((64, 26), (93.1, 74.2)), None, None, True),
        # zero-length final segment: the END vector is meaningless (None); the START end is still readable.
        ("M10,10 L20,20 L20,20", ((10, 10), (20, 20)), None, (-10, -10), False),
    ]

    def flat(v) -> list:
        return [c for p in v for c in p] if isinstance(v[0], (tuple, list)) else list(v)

    def same(got, want) -> bool:
        if got is None or want is None:
            return got is None and want is None
        return all(abs(a - b) < 1e-6 for a, b in zip(flat(got), flat(want)))

    issues: list[str] = []
    for d, want_ep, want_last, want_first, naive_wrong in corpus:
        tag = f'<path d="{d}"/>'
        got_ep = led._endpoints(tag)
        if not same(got_ep, want_ep):
            issues.append(f"_endpoints({d!r}) = {got_ep} — want {want_ep}; the parser is pairing raw path "
                          "numbers positionally again instead of walking the commands")
        for at_last, want in ((True, want_last), (False, want_first)):
            got = led._travel(tag, at_last)
            if not same(got, want):
                issues.append(f"_travel({d!r}, at_last={at_last}) = {got} — want {want}; the arrowhead-angle "
                              "check reads this, so a wrong vector is a bogus head-skims finding")
        if naive_wrong:
            # this row must DISCRIMINATE: positional pairing has to get its endpoint or its end-travel wrong,
            # or the row would pass under the broken code and pin nothing.
            nums = [float(n) for n in re.findall(led._NUM, d)]
            naive_ep = (nums[-2], nums[-1]) if len(nums) >= 4 else None
            naive_tr = (nums[-2] - nums[-4], nums[-1] - nums[-3]) if len(nums) >= 4 else None
            if same(naive_ep, want_ep[1]) and same(naive_tr, want_last):
                issues.append(f"corpus row {d!r} claims to catch positional pairing, but naive pairing lands "
                              "on the right endpoint AND the right travel — it pins nothing; replace it")
    return (FAIL if issues else PASS), issues


def check_outline_model():
    """The outline view's drift + invariant check (audit-only). Re-derives the outline from the book and
    reports: O1 the on-disk artifact matches a fresh derivation; O2/O3/O4 the outline's own invariants.
    Keyed off `book-models/outline.json` + the book prose (via book_ir)."""
    import outline_model as om  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # O1 — drift: the stored artifact equals a fresh derivation.
    outline = om.derive_outline()
    fresh = om.to_jsonable(outline)
    stored = om.load_artifact()
    if stored is None:
        issues.append(f"{rel(om._ARTIFACT)} missing — run `python3 book-models/outline_model.py regenerate`")
    elif stored.get("chapters") != fresh["chapters"] or stored.get("_counts") != fresh["_counts"]:
        issues.append(f"O1 DRIFT: {rel(om._ARTIFACT)} disagrees with a fresh derivation from the book — "
                      f"regenerate with `python3 book-models/outline_model.py regenerate`")

    # O2/O3/O4 — the outline's structural invariants.
    issues.extend(om.invariant_findings(outline))

    # Audit-only: the caller (catalog_tests.py Check(audit_only=True)) renders these as [audt] and excludes
    # them from the fail tally, so returning FAIL-with-issues surfaces them without gating. Kept explicit
    # here so a future promotion to blocking is a one-line flip in catalog_tests.py, not a rewrite.
    return (FAIL if issues else PASS), issues


def check_outcomes_model():
    """The outcomes view's drift + coverage check (audit-only). Re-derives the outcome model from the book
    (declared outcomes + derived candidates) and reports: drift against the on-disk artifact; U1–U7 the
    coverage / honesty invariants (primary drives coverage — every chapter/Part/book is the PRIMARY of an
    outcome; every primary/secondary unit resolves; verb+bloom consistent; every provenance tag cites its
    grounding). Keyed off `book-models/outcomes.json` + `outcomes_declared.json` + the book prose (via
    book_ir)."""
    import outcomes_model as ocm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # Drift — the stored artifact equals a fresh derivation.
    model = ocm.derive_model()
    fresh = ocm.to_jsonable(model)
    stored = ocm.load_artifact()
    if stored is None:
        issues.append(f"{rel(ocm._ARTIFACT)} missing — run "
                      f"`python3 book-models/outcomes_model.py regenerate`")
    elif stored.get("outcomes") != fresh["outcomes"] or stored.get("_counts") != fresh["_counts"]:
        issues.append(f"DRIFT: {rel(ocm._ARTIFACT)} disagrees with a fresh derivation from the book — "
                      f"regenerate with `python3 book-models/outcomes_model.py regenerate`")

    # U1–U7 — coverage (primary-driven) + honesty invariants (unit resolution, verb+bloom, provenance,
    # elaborative-unit resolution).
    issues.extend(ocm.coverage_findings(model))

    # Audit-only: same non-gating contract as check_outline_model — surfaced as [audt], excluded from the
    # fail tally. The uncovered-section list is deliberately NOT included here (it is the expected PoC
    # backlog, not a defect); `python3 book-models/outcomes_model.py gaps` prints it for the author.
    return (FAIL if issues else PASS), issues


def check_claims_model():
    """The claims view's drift + structural check (audit-only). Re-derives the claim model from the
    hand-authored `claims_declared.json` and reports: C7-drift against the on-disk artifact; C1-C6 the
    structural / schema invariants (every home + asserted_at site resolves; every relates_to link resolves;
    every claim carries a contradiction predicate; kind ∈ taxonomy + a distinction names two poles; every
    claim is asserted at ≥1 site or flagged implicit; statement within the word cap). The SEMANTIC
    contradiction check is a review-gate judgment-audit, NOT walked here (DESIGN §4.2). Keyed off
    `book-models/claims.json` + `claims_declared.json` + the outline + sibling models."""
    import claims_model as clm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # C7-drift — the stored artifact equals a fresh derivation.
    fresh = clm.to_jsonable()
    stored = clm.load_artifact()
    if stored is None:
        issues.append(f"{rel(clm._ARTIFACT)} missing — run "
                      f"`python3 book-models/claims_model.py regenerate`")
    elif stored.get("claims") != fresh["claims"] or stored.get("_counts") != fresh["_counts"]:
        issues.append(f"DRIFT: {rel(clm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/claims_model.py regenerate`")

    # C1-C6 — structural / schema invariants (site + link resolution, contradiction predicate, kind + pole
    # shape, assertion coverage, word cap).
    issues.extend(clm.structural_findings())

    # Audit-only: same non-gating contract as the sibling view checks — surfaced as [audt], excluded from
    # the fail tally. A follow-up promotes C1-C6 + freshness to blocking once a clean session confirms the
    # seed drains to 0; the watch-phrase lint (C7) stays audit-only forever (DESIGN §4.2).
    return (FAIL if issues else PASS), issues


def check_chapter_identity():
    """The chapter-identity model's drift + bijection check (BLOCKING — clean at landing). Re-derives the
    identity table from the hand-authored `chapter_identity_declared.json` and reports: drift against the
    on-disk `chapter_identity.json`; CI1–CI5 the bijection invariants (unique labels; every filename on
    disk; asymmetric outline coverage — every outline chapter has a row, the 3 non-outline rows permitted;
    number derivable from the N.M- prefix; title derivable from exactly one `<!-- chapter-title: -->`). This
    is the surrogate-key model the whole book joins against — a forgotten row on ADD or a stale filename on
    rename reddens here. Keyed off `book-models/chapter_identity.json` + `_declared.json` + the outline."""
    import chapter_identity_model as cim  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    fresh = cim.to_jsonable()
    stored = cim.load_artifact()
    if stored is None:
        issues.append(f"{rel(cim._ARTIFACT)} missing — run "
                      f"`python3 book-models/chapter_identity_model.py regenerate`")
    elif stored.get("chapters") != fresh["chapters"] or stored.get("_counts") != fresh["_counts"]:
        issues.append(f"DRIFT: {rel(cim._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/chapter_identity_model.py regenerate`")

    issues.extend(cim.structural_findings())
    return (FAIL if issues else PASS), issues


def check_chapter_identity_conformance():
    """The chapter-template conformance sensor + dangling-label backstop (AUDIT-ONLY first per the repo's
    blocking-lint landing discipline; promoted BLOCKING once the non-conformers drain). Two layers:

    - TEMPLATE (per file): every chapter file carries exactly one `<!-- chapter-title: -->`, exactly one H1
      (counted OUTSIDE fenced code so a `# ` inside a ``` block is not miscounted), and a filename prefix
      agreeing with its outline reading order. This is what makes `title()`/`number()` derivation safe.
    - BACKSTOP (cross-model): every migrated downstream model's chapter-`label` reference resolves to a real
      member of `chapter_identity.labels()` — the precision net for the number-free namespace (the field
      the design calls out, since a bare label shares the slug namespace with outline section-ids).

    The namespace note (a label that also names an outline section-id) is INFORMATIONAL only — permissive
    resolution matches today's `slug ∪ section` behavior, no regression — so it never contributes to the
    fail tally. Keyed off the chapter files + the migrated declared models + the outline."""
    import chapter_identity_model as cim  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []
    # Template legs 1+2 over all 40 chapter files, plus leg 3 (prefix ↔ outline order).
    issues.extend(cim.conformance_findings())
    issues.extend(cim._prefix_order_findings())
    # Dangling-label backstop over the migrated models (skips non-bare-label values on a half-migrated tree).
    issues.extend(_chapter_label_backstop_findings(cim))
    # The namespace note is surfaced but NOT gated — print it, exclude from the fail tally.
    for note in cim._namespace_findings():
        issues.append(note)
    gating = [i for i in issues if not i.startswith("namespace-note:")]
    return (FAIL if gating else PASS), issues


def _chapter_label_backstop_findings(cim) -> "list[str]":
    """Resolve every migrated model's chapter-`label` reference against `cim.labels()`. On a HALF-migrated
    tree a field may still hold a numbered `N.M-slug`; such values are skipped (still gated by the owning
    model's own resolver), so this backstop only reddens on a value that LOOKS like a bare label yet names
    no chapter — the dead-ref class that rotted silently before this model existed."""
    labels = cim.labels()
    out: "list[str]" = []

    def _bare_label_miss(val: str) -> bool:
        # A migrated value: no 'N.M-' prefix, no ':' namespace, not a section-anchor we can't judge here.
        return isinstance(val, str) and bool(val) and not re.match(r"^\d+\.\d+-", val) \
            and ":" not in val and not val.startswith("part-") and val != "book"

    def _load(rel_path: str):
        p = os.path.join(ROOT, rel_path)
        return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else None

    # claims: home + asserted_at chapter refs.
    d = _load("book-models/claims_declared.json")
    for c in (d or []) if isinstance(d, list) else (d or {}).get("claims", []):
        vals = [c.get("home")] + list(c.get("asserted_at", []))
        for v in vals:
            if _bare_label_miss(v) and v not in labels and v not in _section_ids_cache(cim):
                out.append(f"backstop: claims ref {v!r} resolves to no chapter label")

    # chapter_slug-shaped models (field-notes.json, discussion-claims.json): every record's `chapter_slug`
    # must resolve to a current label. This consumes the `_BACKSTOP_LABEL_FIELDS` entries whose field IS a
    # bare `chapter_slug` — the leg the claims walk above did not cover, which let a mis-slugged field note
    # rot silently across the chapter restructures (the 260801/260807 dead-slug class).
    for rel_path, field in cim._BACKSTOP_LABEL_FIELDS:
        if field != "chapter_slug":
            continue
        data = _load(rel_path)
        if data is None:
            continue
        recs = data if isinstance(data, list) else next((v for v in data.values() if isinstance(v, list)), [])
        for r in recs:
            if not isinstance(r, dict):
                continue
            v = r.get("chapter_slug")
            if _bare_label_miss(v) and v not in labels and v not in _section_ids_cache(cim):
                out.append(f"backstop: {rel_path} chapter_slug {v!r} (record {r.get('id', '?')!r}) "
                           f"resolves to no chapter label")
    return out


_SECTION_IDS: "set[str] | None" = None


def _section_ids_cache(cim) -> "set[str]":
    global _SECTION_IDS
    if _SECTION_IDS is None:
        import outline_model as om  # noqa: E402
        _SECTION_IDS = {s.section_id for _c, s in om.derive_outline().sections()}
    return _SECTION_IDS


def check_argument_spine():
    """The argument-spine view's drift + structural check (audit-only first landing). Re-derives the spine
    model from the hand-authored `argument_spine_declared.json` and reports: AS1-drift against the on-disk
    artifact; AS2–AS9 the structural / schema invariants (spine size + order + word cap; every `reconciles`
    link resolves against the claims + big-ideas siblings AND the reconciliation is complete both ways;
    chapter labeling exhaustive over the outline's chapters; every advanced id resolves; chapter exemption
    reasons in the closed enum (AS7); AS8 freshness — every claim's `reviewed_hash` equals its current
    statement hash, so a statement edited without a re-review reddens (the CS5 analogue); AS9 claim
    exemptions — reason in the closed CLAIM_EXEMPT_REASONS enum and key names a spine claim). The FLAG block
    — chapter-side focus smells (a non-exempt chapter advancing 0 or >3 claims) AND claim-side health
    sensors (a non-exempt claim advanced by 0 chapters = gap, only within Part 0/1 = front-loaded, or by
    more than OVERMAP_CAP = an overmapping-audit surface) — is the artifact's `flags` block: editorial
    worklist, deliberately NOT findings here. Keyed off `book-models/argument-spine.json` +
    `argument_spine_declared.json` + the outline + sibling models."""
    import argument_spine_model as asm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # AS1-drift — the stored artifact equals a fresh derivation.
    fresh = asm.to_jsonable()
    stored = asm.load_artifact()
    if stored is None:
        issues.append(f"{rel(asm._ARTIFACT)} missing — run "
                      f"`python3 book-models/argument_spine_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in ("spine", "chapters", "flags", "_counts")):
        issues.append(f"DRIFT: {rel(asm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/argument_spine_model.py regenerate`")

    # AS2–AS7 — structural / schema invariants.
    issues.extend(asm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded
    # from the fail tally. A follow-up promotes AS1–AS7 to blocking after a clean session (the claims
    # model's own landing path); the focus flags never gate.
    return (FAIL if issues else PASS), issues


def check_chapter_shape():
    """The chapter-shape view's drift + structural check (audit-only first landing, rule-#55 discipline).
    Re-derives the shape model from the hand-authored `chapter_shape_declared.json` (joined against the
    argument-spine's exemptions + advances and the outline's chapter tree) and reports: CS1-drift against
    the on-disk artifact; CS2–CS5 the structural / schema invariants (assessment coverage exactly the
    outline's chapters; presence / thesis-target / closing-kind enums; 'none' target coherent with an
    absent thesis link; anchor freshness — a rewritten opening/closing invalidates its assessment). The
    FLAG worklist (failing openings / failing closings / thesis-spine mismatches) is the artifact's
    `flags` block — the Phase-2c refactor worklist, deliberately NOT findings here. Keyed off
    `book-models/chapter-shape.json` + `chapter_shape_declared.json` + the spine + the book prose."""
    import chapter_shape_model as csm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # CS1-drift — the stored artifact equals a fresh derivation.
    fresh = csm.to_jsonable()
    stored = csm.load_artifact()
    if stored is None:
        issues.append(f"{rel(csm._ARTIFACT)} missing — run "
                      f"`python3 book-models/chapter_shape_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in ("chapters", "flags", "_counts")):
        issues.append(f"DRIFT: {rel(csm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/chapter_shape_model.py regenerate`")

    # CS2–CS5 — structural / schema invariants (coverage, enums, coherence, anchor freshness).
    issues.extend(csm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded
    # from the fail tally. A follow-up promotes CS1–CS5 to blocking after a clean session (the claims and
    # spine models' landing path); the flag worklist never gates.
    return (FAIL if issues else PASS), issues


def check_flagship_stack():
    """The flagship-stack view's drift + structural check (audit-only first landing, rule-#55 discipline).
    A flagship stack is a PACKAGE of catalogue entries the alternative appendix deep-dives; this model makes
    the deep-dive TEMPLATE mechanically checkable. Re-derives the model from the hand-authored
    `flagship_stack_declared.json` (joined against the catalogue entries on disk) and reports: FS-drift
    against the on-disk artifact; FS1 join integrity (every `parts[].slug` resolves to a real catalogue
    entry); FS2 page shape (non-empty goal + a GEE `capability` + an overview_figure that EXISTS + ≥ MIN_PARTS
    parts, each with all six template fields non-empty; ids unique + kebab); FS3 figure house-rules (the
    overview figure passes the overflow sensor + the design-token palette); FS5 freshness (the page source
    renders the model's part-set — the figure and every part slug appear). FS4 coverage is a DEFERRED note
    while the model carries fewer than the full seven stacks (surfaced by the model CLI, not a finding here).
    Keyed off `book-models/flagship-stack.json` + `flagship_stack_declared.json` + the catalogue entries."""
    import flagship_stack_model as fsm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # FS-drift — the stored artifact equals a fresh derivation.
    fresh = fsm.to_jsonable()
    stored = fsm.load_artifact()
    if stored is None:
        issues.append(f"{rel(fsm._ARTIFACT)} missing — run "
                      f"`python3 book-models/flagship_stack_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in ("stacks", "_counts")):
        issues.append(f"DRIFT: {rel(fsm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/flagship_stack_model.py regenerate`")

    # FS1–FS3 + FS5 — structural / schema invariants (join, page shape, figure house-rules, freshness).
    issues.extend(fsm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded
    # from the fail tally. A follow-up promotes FS1–FS5 to blocking once all seven stacks are populated and
    # a clean session confirms the drain (the claims / spine / chapter-shape models' landing path).
    return (FAIL if issues else PASS), issues


def check_lit_positioning():
    """The literature-positioning view's drift + structural check (audit-only first landing, rule-#55
    discipline). The Literature-Positioning Pass models every place the book situates itself against outside
    work as an X→Y→Z intervention whose citations nest under the argument spine. Re-derives the model from
    the hand-authored `lit_positioning_declared.json` (joined against the argument spine, references.bib, and
    the book chapters) and reports: LP-drift against the on-disk artifact; LP1 traceability + schema (every
    intervention carries non-empty X/Y/Z; ids unique + kebab; §N section; status + citation relation in the
    closed enums; every citation backs ≥1 spine claim); LP2 thesis join (every `advances_theses` id resolves
    to a real spine claim); LP3 landing integrity (for status:landed records, every citation resolves in
    references.bib AND appears in a target chapter — planned records' cites are PENDING, not a finding);
    LP4 location join (every target_location is a real chapter slug); LP6 citation join (every citation's
    `backs_claims` resolves to a real spine claim — the nest-under-the-spine integrity the substantiation
    aggregator depends on). LP5 (planned-vs-landed burndown) is a DERIVED note surfaced by the model CLI, not
    a finding here. Keyed off `book-models/lit-positioning.json` + `lit_positioning_declared.json` + the
    argument spine + references.bib + the book chapters."""
    import lit_positioning_model as lpm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # LP-drift — the stored artifact equals a fresh derivation.
    fresh = lpm.to_jsonable()
    stored = lpm.load_artifact()
    if stored is None:
        issues.append(f"{rel(lpm._ARTIFACT)} missing — run "
                      f"`python3 book-models/lit_positioning_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in ("interventions", "_counts")):
        issues.append(f"DRIFT: {rel(lpm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/lit_positioning_model.py regenerate`")

    # LP1–LP6 — structural / schema + join invariants (traceability, thesis join, landing integrity,
    # location join, citation join). LP3 for planned records is PENDING, not a finding.
    issues.extend(lpm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded from
    # the fail tally. A follow-up promotes LP1–LP6 to blocking once the LPP prose waves land and a clean
    # session confirms the drain (the spine / chapter-shape / flagship models' landing path).
    return (FAIL if issues else PASS), issues


def check_theory_model():
    """Check the four active propositions, their structural joins, and exact summary-table parity."""
    import theory_of_mage_model as tmm  # noqa: E402 — path set above; the book-model package

    issues = list(tmm.all_findings())

    return (FAIL if issues else PASS), issues


def check_theory_migration_regressions():
    """Exercise missing/duplicate IDs, unknown joins, projection drift, and prose anchors."""
    import io
    import unittest
    from tests.test_theory_propositions import FourPropositions
    output = io.StringIO()
    result = unittest.TextTestRunner(stream=output).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(FourPropositions))
    issues = [] if result.wasSuccessful() else [output.getvalue()]
    return (FAIL if issues else PASS), issues


def check_industry_theory_joins():
    """Only IC4 active-proposition joins gate; other industry findings remain audit-only."""
    import industry_cases_model as icm
    issues = [f for f in icm.structural_findings() if f.startswith("IC4 ")]
    return (FAIL if issues else PASS), issues


def check_industry_cases():
    """The industry-cases model's schema + join check (audit-only first landing, rule-#55 discipline). The
    book's external-evidence base (`industry_cases_declared.json`) is a queryable model: a six-site roster
    (Cloudflare authored + five pending-writeup stubs) whose authored records project a DocAble+authored
    correspondence matrix. Re-derives the model and reports the STATUS-AWARE joins — IC1 schema/traceability
    (kebab-unique id; a stub needs only the roster minimum; an authored record additionally carries in-range
    enums + correspondence/descriptive vocabs), IC2 citation join (authored citation_key resolves in
    references.bib AND citations.json), IC3 construct join (every cell resolves against the declared construct
    universe), IC4 proposition join (every propositions[] id resolves to an active theory proposition), IC6 roster
    guard (record id-set == roster id-set + field agreement), and audit-only IC7 scale-fact presence. IC5
    matrix parity is VACUOUS this wave — the matrix is not yet authored into a chapter page. Keyed off
    `book-models/industry_cases_declared.json` + references.bib + citations.json + theory_of_mage_declared.json."""
    import industry_cases_model as icm  # noqa: E402 — path set above; the book-model package

    issues = list(icm.all_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded from
    # the fail tally. A follow-up flips IC1-IC6 to blocking once a clean session confirms the drain (and the
    # prose wave wires IC5 matrix parity onto a real page).
    return (FAIL if issues else PASS), issues


def check_capability_ladder():
    """The capability-ladder model's drift + structural check (audit-only first landing, rule-#55 discipline).
    The book's ONE canonical 8-rung Representation Capability Ladder — the TEACHING abstraction projected into
    the opening figure, the new Part 2 explanatory ladder, the Part 4 adoption path, the Appendix-A stacks,
    the Appendix-E skill rung, and the Part 5 comparative. Re-derives the model from the hand-authored
    `capability_ladder_declared.json` (joined against the 12-rung modeling_ceiling_ladder in
    industry_cases_declared.json) and reports: CL0-drift against the on-disk artifact; CL1 (rung id + order
    1..N contiguous with N==8 + non-empty text + closed lean enum), CL2 (the modeling_ceiling_map is a TOTAL
    12->8 join — covers every empirical rung and every value resolves to a teaching rung, so the ladder that
    TEACHES and the matrix that MEASURES cannot diverge), CL3 (the closed anti-CMM guard is present). Keyed
    off `book-models/capability-ladder.json` + `capability_ladder_declared.json` + industry_cases_declared.json."""
    import capability_ladder_model as clm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # CL0-drift — the stored artifact equals a fresh derivation.
    fresh = clm.to_jsonable()
    stored = clm.load_artifact()
    if stored is None:
        issues.append(f"{rel(clm._ARTIFACT)} missing — run "
                      f"`python3 book-models/capability_ladder_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in ("guard", "gradient", "rungs", "modeling_ceiling_map", "_counts")):
        issues.append(f"DRIFT: {rel(clm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/capability_ladder_model.py regenerate`")

    # CL1–CL3 — structural / schema invariants (rung shape + total 12->8 join + anti-CMM guard).
    issues.extend(clm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded from
    # the fail tally. A follow-up promotes CL1–CL3 to blocking once a clean session confirms the drain.
    return (FAIL if issues else PASS), issues


def check_factory_vocabulary():
    """The factory-vocabulary model's drift + structural check (audit-only first landing, rule-#55
    discipline). Chapter 5's INTERNAL EDITING vocabulary — never printed in the book — REDUCED to a
    four-term core, each term answering a different question: a WHOLE (the factory) holding three PARTs (the
    fabricator, who does the work; the model, what describes what should be built; the tool, what the
    fabricator works with) plus a ROLE (control, what bounds its freedom), and an ENVIRONMENT naming what
    their arrangement creates. One formulation teaches it: `Fabricators build the product from models, using
    tools, subject to controls.` Re-derives the model from the hand-authored
    `factory_vocabulary_declared.json` and reports: FV0-drift against the on-disk artifact; FV1 (node id +
    closed node_kind enum + non-empty question, role test AND negative rule), FV2 (cardinality — one whole,
    one role, one environment, three parts; and a node declaring a RETIRED node_kind is refused by name, so
    the 'apparatus is a fourth category / capital is a fifth' error cannot be re-opened), FV3 (four terms,
    four DIFFERENT questions — two terms sharing a question means one is redundant), FV4 (the anti-bin guard
    is present and `control` carries a non-empty discriminator plus real `realized_by` edges — a control is
    realized THROUGH the parts and must never be read as a fourth bin beside them), FV5 (parts and role hang
    off the whole; only the role carries the role's fields), FV6 (the foreshadowing map joins onto the core),
    FV7 (misuse tiers + usage licences resolve), FV8 (every `author_named_sections` row carries an id and
    names a file that exists, so a renamed chapter reddens rather than silently emptying the two-way gap
    report), FV9 (the reduction's own invariants: the formulation is present and scoped to real files; every
    retired term states why it left, what to say instead, and the scope it is banned in; an exemption that
    overlaps no banned word is dead config; and no retired phrase collides with a live node label). Keyed
    off `book-models/factory-vocabulary.json` + `factory_vocabulary_declared.json`."""
    import factory_vocabulary_model as fvm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # FV0-drift — the stored artifact equals a fresh derivation.
    fresh = fvm.to_jsonable()
    stored = fvm.load_artifact()
    keys = ("partition", "formulation", "formulation_scope", "nodes", "retired_terms", "usage_licences",
            "foreshadowing", "foreshadowing_scope", "misuse_collocations", "author_named_sections",
            "_counts")
    if stored is None:
        issues.append(f"{rel(fvm._ARTIFACT)} missing — run "
                      f"`python3 book-models/factory_vocabulary_model.py regenerate`")
    elif any(stored.get(k) != fresh[k] for k in keys):
        issues.append(f"DRIFT: {rel(fvm._ARTIFACT)} disagrees with a fresh derivation — regenerate "
                      f"with `python3 book-models/factory_vocabulary_model.py regenerate`")

    # FV1–FV9 — structural / schema invariants over the vocabulary.
    issues.extend(fvm.structural_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded from
    # the fail tally. A follow-up promotes FV1–FV9 to blocking once a clean session confirms the drain.
    return (FAIL if issues else PASS), issues


def check_supporting_sources():
    """The supporting-sources model's schema + join check (audit-only first landing, rule-#55 discipline). The
    book's Tier-2 corroboration corpus (`supporting_sources_declared.json`) is a queryable SIBLING of the Tier-1
    industry-cases model: 19 records (18 engineering reports; Stripe split into two sharing one citation_key),
    each naming the single claim it reinforces, the exact manuscript anchor it sits beside, its render channel,
    and a caution. Re-derives the model and reports the joins — SS1 destination resolves (chapter label or
    appendix stem; a non-null anchor resolves inside the chapter), SS2 closed-vocab membership + SS2b citation
    join (citation_key resolves in references.bib AND citations.json), SS3 id shape/uniqueness, SS4 render-gate
    coherence (a body-known-use must be confirmed/adjusted), SS5 caution presence for vendor sources, SS6
    construct pointer resolves against the Tier-1 construct universe, SS7 encoded channel == the deterministic
    render_channel projection. On first landing every citation_key is TO-ADD (the bib batch is a separate
    single-writer pass), so SS2b reports one finding per record — expected, non-gating. Keyed off
    `book-models/supporting_sources_declared.json` + references.bib + citations.json + industry_cases_declared.json."""
    import supporting_sources_model as ssm  # noqa: E402 — path set above; the book-model package

    issues = list(ssm.all_findings())

    # Audit-only: same non-gating contract as the sibling first landings — surfaced as [audt], excluded from
    # the fail tally. A follow-up flips SS1-SS4 to blocking once a clean session confirms the drain.
    return (FAIL if issues else PASS), issues


def check_research_agenda():
    """Check the four proposition-testing directions, strict joins, count, and source-heading parity."""
    import research_agenda_model as ram  # noqa: E402 — path set above; the book-model package

    issues = list(ram.all_findings())

    return (FAIL if issues else PASS), issues


def check_metaphor_spans():
    """The metaphor + slogan registry's structural + overlap check (audit-only first landing, rule-#55
    discipline). The model (`book-models/metaphor-spans.json`) records every sustained metaphor's span —
    introduced -> pays off — plus its `recurrence` (core = always live, exempt / local = must pay off before
    the next local) AND every registered slogan (its canonical phrasing, scope, and the idea it elaborates),
    so three house rules are measurable: never open a 2nd metaphor before the 1st pays off; one canonical
    slogan per idea; ration polished slogans. This re-derives the model and reports: the STRUCTURAL
    invariants for BOTH kinds (well-formedness, page + anchor resolution, local-has-payoff / core-does-not,
    scope enum, the ratified 8-core/11-local + 6/1/1-slogan split, elaborates-resolves = dangling class f,
    one-invoke-by-name-canonical-per-idea = competing class a); and that the computed OVERLAP set equals the
    ratified set (0 today). The vehicle-collision check + the audit-only density classes (b/c/d/e) are
    surfaced by the model CLI / lint_slogan_density.py, not asserted here. Keyed off
    `book-models/metaphor-spans.json` + the book chapters (for anchor resolution)."""
    import metaphor_spans_model as msm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # STRUCTURAL — schema + resolution invariants for both kinds (blocking half in catalog.py validate).
    issues.extend(msm.structural_findings())

    # The editorial metric — the computed overlap set must equal the ratified set (0 today).
    overlaps = msm.overlap_findings()
    if len(overlaps) != msm.EXPECT_OVERLAPS:
        issues.append(f"overlap count {len(overlaps)} != ratified {msm.EXPECT_OVERLAPS} — "
                      f"a new local overlaps an unpaid-off local; ratify (overlap_ok) or fix the span")
        issues.extend(overlaps)

    # Audit-only: same non-gating contract as the sibling first landings — the structural half is BLOCKING in
    # catalog.py validate, but the overlap half lands audit-only until a clean session promotes it. A follow-up
    # flips the overlap metric blocking (the spine / chapter-shape / flagship models' landing path).
    return (FAIL if issues else PASS), issues


def check_metaphor_slogan_index():
    """The slogan/metaphor OCCURRENCE-INDEX freshness check (BLOCKING in catalog.py validate). The derived
    `book-models/metaphor-slogan-index.json` inverts every registered slogan (canonical + competitor phrases)
    and every local metaphor (its distinctive image name) onto the sites + nearest anchors it appears at in
    the built book HTML — re-derived each run, so it cannot drift. A page edited / rebuilt without
    regenerating the index is the finding, mirroring `check_projection_index`'s freshness half. Keyed off
    `book-models/metaphor-slogan-index.json` + the built book-web HTML."""
    import metaphor_slogan_index_model as msi  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []
    issues.extend(msi.freshness_findings())
    return (FAIL if issues else PASS), issues


def check_slogan_density():
    """The slogan-density worklist (AUDIT-ONLY, rule-#55 first landing). Reads the registry + occurrence-index
    + the book's `<!-- slogan: id -->` tags and reports the four ration classes: (b) a competitor phrase still
    at full strength, (c) a canonical over its ration budget or two occurrences clustered within a window,
    (d) a used-once slogan/metaphor appearing more than once, (e) a tag naming no registered slogan or a
    registered slogan with no tag. The Part-1 prose is over-sloganed, so this lands audit-only-first — the
    findings are the net-subtractive fix-wave worklist, not a gate. The two born-blocking classes
    (a competing-canonical, f dangling) are asserted by `check_metaphor_spans` instead. Keyed off
    `book-models/metaphor-spans.json` + `metaphor-slogan-index.json` + the book chapters."""
    import lint_slogan_density as lsd  # noqa: E402 — path set above; the book-model package

    issues: list[str] = list(lsd.audit_findings())
    # Audit-only: surfaced as [audt], non-gating — the fix-wave drives it to 0, then a follow-up promotes.
    return (FAIL if issues else PASS), issues


def check_reverse_index():
    """The reverse index's two-kind drift check (audit-only). The reverse index inverts every built view's
    forward references into `{md symbol -> [dependent view elements]}`; it re-derives from the views each
    run, so it cannot itself drift — but its two mechanical drift kinds are checked here:

      - FRESHNESS — the materialized `book-models/reverse_index.json` equals a fresh inversion. A view
        edited without regenerating the index is the finding.
      - STRUCTURAL — every view->md reference resolves against the CURRENT source. A dangling section id /
        chapter / part a view points at (that the book no longer defines) is the finding. The reverse
        index makes this one walk over the inverted edges.

    Keyed off `book-models/reverse_index.json` + the built views + the book prose (via book_ir)."""
    import reverse_index as ri  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []

    # FRESHNESS — the stored artifact equals a fresh inversion.
    fresh = ri.to_jsonable()
    stored = ri.load_artifact()
    if stored is None:
        issues.append(f"{rel(ri._ARTIFACT)} missing — run "
                      f"`python3 book-models/reverse_index.py regenerate`")
    elif stored.get("index") != fresh["index"] or stored.get("_counts") != fresh["_counts"]:
        issues.append(f"DRIFT: {rel(ri._ARTIFACT)} disagrees with a fresh inversion from the views — "
                      f"regenerate with `python3 book-models/reverse_index.py regenerate`")

    # STRUCTURAL — every view->md reference resolves against the current source.
    issues.extend(ri.structural_findings())

    # Audit-only: same non-gating contract as the sibling view checks — surfaced as [audt].
    return (FAIL if issues else PASS), issues


def check_projection_index():
    """The PROJECTION-INDEX sync gates (audit-only first landing, rule-#55). The projection metamodel names
    the book's rendered surfaces (`projections.json`, authored) and inverts every tracked concept slug onto
    the built HTML sites it appears in (`projection-index.json`, derived). Three mechanical gates, mirroring
    the reverse-index freshness discipline:

      - FRESHNESS — the on-disk `projection-index.json` equals a fresh scan of the built HTML. A page
        rebuilt without regenerating the index is the finding. Same shape as `check_reverse_index`.
      - COMPLETENESS / JOIN — every served HTML surface is claimed by EXACTLY ONE `projections.json` record
        (no orphan surface, no double-claim), and every index site resolves to a real built file.
      - SITE-HOME RECONCILE — the stale-`site_home` catch: a definition marked book-only (`site_home:"N/A"`)
        whose concept has a dedicated website concept page (the Churn case) is a contradiction.

    Keyed off `book-models/projections.json` + `projection-index.json` + the built HTML."""
    import projections_model as pm  # noqa: E402 — path set above; the book-model package

    issues: list[str] = []
    issues.extend(pm.freshness_findings())
    issues.extend(pm.completeness_findings())
    issues.extend(pm.site_home_findings())

    # Audit-only: same non-gating contract as the sibling view checks — surfaced as [audt]. The site-home
    # reconcile surfaces 1 finding today (churn), so this lands audit-only-first (rule #55); a follow-up
    # promotes the freshness + completeness halves to blocking once a clean session confirms they stay 0.
    return (FAIL if issues else PASS), issues


def check_projection_scan_hoist_parity():
    """BLOCKING soundness net for the projection-index scan hoist, the sibling of
    `tests.book.check_index_scan_hoist_parity`. `build_index` was made O(surfaces) instead of
    O(terms x surfaces) by (a) hoisting the CSS-var strip into a per-file `prepare_text` and (b) putting a
    case-insensitive literal pre-filter in front of the whole-word boundary scan, which a leading lookbehind
    makes ~4x more expensive than a bare literal search. 29 terms x 233 surfaces re-stripped and re-scanned
    the same 8.7 MB into 252 MB; 88% of those (term, surface) pairs score 0.

    The gate is `lookbehind + escape(term) + lookahead` under `re.I`, so it can only match where the bare
    literal occurs case-insensitively — the pre-filter's claim. The REFERENCE embedded below IS the
    pre-optimization one-liner, verbatim, computed independently of the production path, so agreement proves
    the hoist changed speed and not output. Three legs, all sub-millisecond:

      - HOIST: `prepare_text(t)[0]` equals the strip it replaced, and the casefolded twin is a casefold of
        it — a per-file normalization that is still a pure function of the file.
      - PARITY: `count_prepared` equals the naive reference on an adversarial corpus — the boundary rules
        (hyphen-joined, word-joined, `--var` tokens), case-insensitivity, phrase terms, repeat counts, and
        the OVERLAPPING-TERM case the live registry really contains (`agent` inside `engineered agent
        loop`, `model` inside `model zoo`), which is why the scan cannot be collapsed into one alternation.
      - PRE-FILTER SOUNDNESS: the skip decision never hides a match. Every row the pre-filter rejects must
        have a naive count of 0, and the Unicode folds `re.I` honours must not be skipped. U+017F LATIN
        SMALL LETTER LONG S is the DISCRIMINATING one: `re.I` matches it against `s`, `casefold()` maps it
        to `s`, but `str.lower()` leaves it alone — so a "simplify casefold() to lower()" edit skips a pair
        the gate would have counted, and only this leg notices. (U+212A KELVIN SIGN is covered too, but
        `lower()` folds it as well, so it does NOT discriminate — it is here as a second fold case, not as
        the pin.) Both are written as `\\u` escapes: as raw glyphs an editor or a copy-paste round-trip
        normalizes them to ASCII, which silently empties the leg.

    Totality over the LIVE corpus is held by `check_projection_index`'s FRESHNESS leg, which compares the
    whole derived index against the committed artifact on every run; this check pins the predicate itself,
    including the inputs the live corpus does not happen to contain today."""
    import projections_model as pm  # noqa: E402 — path set above; the book-model package

    def naive(text: str, term: str) -> int:
        """The pre-optimization algorithm, verbatim — the oracle."""
        stripped = pm._CSS_VAR.sub(" ", text)
        return len(re.findall(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", stripped, re.I))

    issues: list[str] = []

    # (A) HOIST — the normalization still depends only on the file.
    for name, text in [
        ("css-var", "a --diagram-churn b churn --model-bridge-fill model bridge"),
        ("mixed-case", "Churn CHURN cHuRn"),
        ("empty", ""),
        ("unicode", "Model \u212ao\u017fmos model zoo"),
    ]:
        prepared = pm.prepare_text(text)
        if prepared[0] != pm._CSS_VAR.sub(" ", text):
            issues.append(f"hoist: prepare_text({name!r}) stripped text != the strip it replaced")
        if prepared[1] != prepared[0].casefold():
            issues.append(f"hoist: prepare_text({name!r}) folded twin != stripped.casefold()")

    # (B) PARITY + (C) PRE-FILTER SOUNDNESS over an adversarial corpus. Each row is (text, term); the
    # expectation is whatever the naive reference says — the reference is the oracle, not a hand-written
    # number, so a row cannot be mis-transcribed.
    terms = ["churn", "model", "model zoo", "model bridge", "agent", "engineered agent loop",
             "engineering", "software engineering", "engineering capital", "governance mechanism",
             # A non-ASCII TERM (not merely non-ASCII text). `re.I` folding is symmetric, so this pattern
             # matches plain 'software engineering' in prose; the pre-filter must fold the TERM the same way
             # it folds the text. Every term the live registry carries today is an ASCII slug, so without
             # this row a `term.casefold()` -> `term.lower()` edit is invisible while being unsound.
             "\u017foftware engineering"]
    texts = [
        "",
        "churn",
        "Churn churn CHURN",
        "bi-churn --diagram-churn churn-rate prechurn",
        "--diagram-churn churn",                      # the var strip must expose the real use
        "the model zoo holds a model and a model bridge",   # overlapping terms, all must count
        "engineered agent loop needs an agent; the agent loop is engineered",
        "software engineering is engineering; engineering capital is not",
        "a governance mechanism governs. Governance Mechanism again.",
        "model’s model-driven modeller model",    # boundary: apostrophe / hyphen / suffix
        "MODEL ZOO\nmodel\tzoo",                      # newline/tab are not the phrase's space
        "\u212aelvin model zoo",        # U+212A KELVIN SIGN: re.I folds it to 'k' (so does lower())
        "\u017foftware engineering",    # U+017F LONG S: re.I + casefold fold to 's'; lower() does NOT
        "nothing relevant here at all",
        # Two SAME-LENGTH, different-content rows with different counts. A memo keyed on a text
        # DIGEST rather than the text (len, or a truncated hash) collides here and serves the wrong
        # count; without a length collision in the corpus that class is invisible.
        "churn churn zzzz",
        "model model zzzz",
    ]
    skipped = 0
    for text in texts:
        prepared = pm.prepare_text(text)
        for term in terms:
            want = naive(text, term)
            got = pm.count_prepared(prepared, term)
            if got != want:
                issues.append(f"parity: count_prepared({text!r}, {term!r}) = {got}, reference = {want}")
            if term.casefold() not in prepared[1]:
                skipped += 1
                if want != 0:
                    issues.append(f"pre-filter UNSOUND: skipped {term!r} in {text!r} but reference "
                                  f"counts {want} — the skip predicate hides a real match")
    if not skipped:
        issues.append("pre-filter soundness leg is vacuous — no row exercised the skip path; the corpus "
                      "no longer tests what it claims to test")

    # (D) The fold-direction pin, driven through the PRODUCTION path (`count_prepared`) rather than a
    # re-derived copy of the skip predicate — so narrowing the fold ANYWHERE (in `prepare_text`'s folded
    # twin or in `count_prepared`'s test) is caught, not just a textual edit to one of them. U+017F is the
    # discriminating row: `re.I` and `casefold()` fold it to 's', `str.lower()` leaves it, so a
    # casefold->lower edit returns 0 here while the reference still counts 1.
    for text, term in [("\u212aelvin model zoo", "model zoo"),
                       ("\u017foftware engineering", "software engineering")]:
        want = naive(text, term)
        if want == 0:
            issues.append(f"corpus rot: {text!r} no longer matches {term!r} under re.I, so it no longer "
                          f"pins the fold direction — re-pick a glyph `re.I` still folds")
        elif pm.count_prepared(pm.prepare_text(text), term) != want:
            issues.append(f"fold-direction REGRESSION: {term!r} in {text!r} counts 0 but the reference "
                          f"counts {want} — the fold narrowed (casefold() -> lower()?) and the pre-filter "
                          f"now skips a pair the gate would have counted")

    return (FAIL if issues else PASS), issues


def check_print_appendix_projection():
    """Guards the print/web appendix split against silent drift from catalogue-classification.json
    (audit-only first landing, rule-#55). The PRINT appendix emits a page only for the flagship subset; the
    WEB catalogue keeps all entries. This re-derives the flagship set from the classification + the print
    manifest and asserts: (1) every flagship slug names a real catalogue entry (no phantom print page);
    (2) every keep-as-L2 (canonical) entry is either emitted as a print flagship OR explicitly listed in the
    manifest's `appendix_exclude` — a canonical mechanism cannot silently vanish from print without being
    declared web-only; (3) every `print_promotion` names a NON-canonical (demoted / lifted / merged) entry,
    since promoting an already-canonical mechanism is redundant. Keyed off
    `book-models/catalogue-classification.json` + `book-models/print-appendix-manifest.json`."""
    book_dir = os.path.join(ROOT, "book")
    if book_dir not in sys.path:
        sys.path.insert(0, book_dir)
    import build_book as bb  # noqa: E402 — path set above; the book renderer

    issues: list[str] = []
    cls = bb._load_classification()                 # {slug: {"head", "parent"}} — also validates the manifest
    manifest = bb._load_print_manifest(cls)
    flagship = bb._flagship_slugs()
    entries = {rec["slug"] for rec in bb._appendix_entries()}
    keep_as_l2 = {s for s, r in cls.items() if r["head"] == "keep-as-L2"}
    exclude = set(manifest.get("appendix_exclude", []))
    promotions = set(manifest.get("print_promotions", []))

    # (1) flagship ⊆ real catalogue entries — no phantom print page.
    for s in sorted(flagship - entries):
        issues.append(f"flagship slug {s!r} names no catalogue entry under agent/ · models-bridge/ · "
                      f"product/ (phantom print page)")
    # (2) every keep-as-L2 is a print flagship OR a declared web-only exclude — no silent vanishing.
    for s in sorted(keep_as_l2 - flagship - exclude):
        issues.append(f"keep-as-L2 {s!r} is neither a print flagship nor in the manifest's appendix_exclude "
                      f"— a canonical mechanism left print without being declared web-only")
    # (3) a promotion must not already be canonical (keep-as-L2) — that would be a redundant promotion.
    for s in sorted(promotions & keep_as_l2):
        issues.append(f"print_promotion {s!r} is already keep-as-L2 — redundant (promotions are for "
                      f"demoted / lifted entries)")

    return (FAIL if issues else PASS), issues


def check_part_title_parity():
    """Part-title parity (rule-#33; AUDIT-ONLY-first). Two SSOTs name each Part: the reader-facing
    `build_book._PART_TITLES` (drives running-heads, openers, the `{{part:N}}` substitution, the
    book-map) and the pedagogy digest's `outcomes_model.PART_TITLES` (drives the Module tier + reviewable
    digest). They MUST agree on every Part number both define, or a Part is named one thing to the reader
    and another in the learning-outcomes model. This holds them in step so a future rename of one is caught
    against the other. Compares the shared keys (back matter part 7 lives only in the renderer; front matter
    part 0 in both)."""
    book_dir = os.path.join(ROOT, "book")
    if book_dir not in sys.path:
        sys.path.insert(0, book_dir)
    import build_book as bb  # noqa: E402 — path set above; the book renderer
    import outcomes_model as ocm  # noqa: E402 — path set above; the pedagogy-digest model

    issues: list[str] = []
    render_titles = bb._PART_TITLES
    outcome_titles = ocm.PART_TITLES
    for part in sorted(set(render_titles) & set(outcome_titles)):
        if render_titles[part] != outcome_titles[part]:
            issues.append(
                f"Part {part} title drift: build_book._PART_TITLES = {render_titles[part]!r} but "
                f"outcomes_model.PART_TITLES = {outcome_titles[part]!r} — rename both, or import one SSOT")

    return (FAIL if issues else PASS), issues


def _principle_stated_in_body(part_dir: str, name: str, point_slug: str) -> bool:
    """Resolve a canonical point to a visible, nonempty principle statement in its body chapter.

    Use the book IR's point-to-paragraph structure, not an incidental explanatory phrase such as
    "In other words". A comment, code example, detached heading, or Part opener cannot stand in for
    the statement. This checks presence and placement; semantic fidelity remains an editorial review.
    """
    import book_symbols as bs

    ir = bs.book_ir
    # Retain compatibility with the retired Thesis name and both house punctuation forms.
    lead = re.compile(rf"\*\*\s*(?:The\s+)?{re.escape(name)}\s+(?:Thesis|Principle)\s*[.:]\s*\*\*", re.I)
    d = os.path.join(ROOT, "book", part_dir)
    if not os.path.isdir(d):
        return False
    for fn in os.listdir(d):
        if not fn.endswith(".md") or fn.startswith("00-"):
            continue
        with open(os.path.join(d, fn), encoding="utf-8") as source:
            text = source.read()
        chapter = ir.parse_records([{"slug": fn[:-3], "part": 0, "body_md": text}]).chapters[0]
        blocks = chapter.blocks
        for i, block in enumerate(blocks):
            if block.point_slug != point_slug:
                continue
            j = i + 1
            # Index metadata may sit between the point and its paragraph. A different point may not.
            while (j < len(blocks) and blocks[j].kind is ir.BlockKind.DIRECTIVE
                   and blocks[j].directive != "point"):
                j += 1
            if j == len(blocks):
                continue
            visible = re.sub(r"<!--.*?-->", "", blocks[j].raw, flags=re.S).strip()
            if blocks[j].kind is ir.BlockKind.BLOCKQUOTE and any(
                    directive.directive == "principlebox" for directive in blocks[i + 1:j]):
                # The chapter-end restatement has a named heading and ordinary
                # body text inside the explicitly marked principle box.
                lines = re.sub(r"^> ?", "", visible, flags=re.M).splitlines()
                if (lines and lines[0] == f"### {name} Principle"
                        and any(re.match(r"^\w", line.strip()) for line in lines[1:])):
                    return True
            if blocks[j].kind is not ir.BlockKind.PARA:
                continue
            match = lead.match(visible)
            if match and re.search(r"\w", visible[match.end():]):
                return True
    return False


def check_link_integrity():
    """Whole-book chapter-link integrity (BLOCKING). Scans every book markdown source (frontmatter + all
    Parts + the appendix trees) for number-bearing chapter links (`](N.M-slug.html)`) and `{{part:N}}`
    tokens and asserts each resolves to a live chapter slug / part. This is the PRIMARY correctness net for
    a renumber: it catches a stale-number link at the SOURCE (renumber-aware — a link fails even while the
    old-numbered `.html` still sits on disk before a rebuild), the one dangling class the build's orphan
    gate (which catches the reverse) and the post-build HTML scanner cannot see at the source. Appendix /
    mechanism cross-references are build-rewritten and validated post-build by `check_html_links`, so they
    are deliberately out of scope here. Keyed off `book-models/link_integrity_check.py` + the book sources."""
    import link_integrity_check as lic  # noqa: E402 — path set above; the whole-book link net

    issues = [f"{f.file}:{f.line} -> {f.target} ({f.kind})" for f in lic.findings()]
    return (FAIL if issues else PASS), issues


def check_close_label_integrity():
    """Named-reference -> current-identity integrity for the Part-IV 'portable moves' close (C5, BLOCKING —
    rule #55). The close cites conceptual destinations by NAME (`[The Governed Environment](3.3-…)`,
    `[Brownfield Progress Gauge](appendix-d-…)`); `check_link_integrity` proves the HREF resolves, this proves
    the named LABEL still matches the destination's CURRENT identity — a chapter title (chapter_identity_model)
    or an operator-card title (operator-cards.json). A renamed chapter/card leaves the label stale:
    map::territory drift IN the manuscript. Consumes the two existing identity resolvers (§G-5), sanctions
    legitimate short-forms via an alias registry. Landed audit-only at round-8 W1 (one finding open); the W3
    fix-wave drained it to 0, so this is now PROMOTED TO BLOCKING — a future chapter/card rename re-reddens
    the suite. Keyed off `book-models/link_integrity_check.py::close_label_findings` + operator-cards.json +
    the chapter titles."""
    import link_integrity_check as lic  # noqa: E402 — path set above; the 2nd findings-function (C5)

    issues = lic.close_label_findings()
    return (FAIL if issues else PASS), issues


def check_canon_pins():
    """R3 principle-presence guard + R5 cycle pin (both blocking).

    R3 — each Modeling/Alignment claim in the argument spine must have its named statement at the
    canonical paragraph point in a body chapter of its Part. Point IDs survive copyedits; a specific
    transition phrase does not. Removing a statement, leaving only metadata, or moving it solely to
    an opener still fails the guard.

    R5 — INV-3 (one backbone, many resolutions): the ONE 3-line-method wording (`canon_cycle_declared.json`)
    must be reused VERBATIM by every surface that states the MAGE cycle (the Part-IV opener box, the Preface
    cycle paragraph, the cycle figure), each carrying the `mage-cycle` anchor. Any anchored surface whose text
    omits the pinned wording is a drift finding."""
    import json as _json

    issues: list[str] = []

    # R3 — join the argument-spine claims to their stable manuscript points.
    spine_path = os.path.join(_BOOK_MODELS, "argument_spine_declared.json")
    with open(spine_path, encoding="utf-8") as source:
        spine = _json.load(source)
    by_id = {c["id"]: c for c in spine.get("spine", spine.get("claims", []))}
    for principle_id, name, part_dir, point_slug in (
        ("modeling-principle", "Modeling", "part3", "the-modeling-principle-in-its-weakest-form"),
        ("alignment-principle", "Alignment", "part4", "the-alignment-principle-stated-whole"),
    ):
        if principle_id not in by_id:
            issues.append(f"R3: argument_spine_declared.json carries no {principle_id!r} claim to pin against")
            continue
        if not _principle_stated_in_body(part_dir, name, point_slug):
            issues.append(
                f"R3 canon guard: {name} Principle statement is missing from point {point_slug!r} "
                f"in {part_dir}/ body chapters (argument-spine {principle_id!r}); restore the point "
                f"and its following named, nonempty statement. An opener or metadata alone is insufficient.")

    # R5 — the 3-line-method cycle pin. Any `mage-cycle`-anchored surface must carry the pinned wording.
    with open(os.path.join(_BOOK_MODELS, "canon_cycle_declared.json"), encoding="utf-8") as source:
        cycle = _json.load(source)
    pinned = cycle["three_line_method"]
    anchor = cycle.get("anchor", "mage-cycle")
    if not pinned.strip():
        issues.append("R5: canon_cycle_declared.json three_line_method is empty — the pin has no SSOT")
    anchor_re = re.compile(rf"\{{#\s*{re.escape(anchor)}\s*\}}|<!--\s*{re.escape(anchor)}\s*-->", re.I)
    book_dir = os.path.join(ROOT, "book")
    # The R5 corpus is the book's own markdown. This walk carried no exclusion at all, so it opened and
    # regex-scanned the 388 `.md` files of the vendored npm tree for the cycle anchor — 2,218 of its
    # 2,914 directory opens, governing somebody else's package docs by the book's canon. Pruned: 696
    # opens, same findings. `skip_hidden=False` keeps the dotted directories this `os.walk` descended.
    for md in pruned_walk.walk_files(book_dir, (".md",),
                                     discard=pruned_walk.named("node_modules"), skip_hidden=False):
        with open(md, encoding="utf-8") as source:
            text = source.read()
        if anchor_re.search(text) and pinned not in text:
            issues.append(
                f"R5 cycle pin: {rel(md)} carries the {anchor!r} anchor but does "
                f"not state the pinned 3-line method verbatim — reuse canon_cycle_declared.json wording")

    return (FAIL if issues else PASS), issues


def check_bookmath_native_mappings():
    """Every declared math command renders as MathML and compiles as native LaTeX.

    This replaces the obsolete LaTeX-to-Typst probe. The vocabulary is still derived
    from bookmath's tables, including unused symbols; wrong web glyphs or unsupported
    print commands fail before they are first used in a manuscript.
    """
    import ast
    import importlib.util
    import pathlib
    import shutil
    import xml.etree.ElementTree as ET

    src = pathlib.Path(ROOT) / "book" / "bookmath.py"
    tree = ast.parse(src.read_text())
    mappings = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or not isinstance(node.value, ast.Dict):
            continue
        try:
            table = ast.literal_eval(node.value)
        except (ValueError, TypeError):
            continue
        mappings.update({key: value[0] for key, value in table.items()
                         if isinstance(value, tuple) and len(value) == 2
                         and isinstance(value[0], str)})
    if not mappings:
        return FAIL, ["bookmath has no declared symbol/spacing vocabulary — math probe is broken"]

    def load(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    bookmath = load("native_math_probe_bookmath", src)
    issues = []
    for command, expected in mappings.items():
        try:
            math = ET.fromstring(bookmath.to_mathml("\\" + command))
            if command in bookmath._SPACING:
                widths = [node.attrib.get("width") for node in math.iter()
                          if node.tag.endswith("mspace")]
                if expected + "em" not in widths:
                    issues.append(f"\\{command}: MathML spacing lost {expected}em")
            elif expected not in "".join(math.itertext()):
                issues.append(f"\\{command}: MathML does not contain its declared glyph {expected!r}")
        except Exception as exc:
            issues.append(f"\\{command}: MathML projection failed: {exc}")
    # The manuscript's annotations must remain below their expressions, with
    # meaningful line breaks, in the web edition as well as native LaTeX.
    annotated = r"\underbrace{x}_{\substack{\text{first line}\\\text{second line}}}"
    nested = r"\frac{\underbrace{x}_{\substack{a\\b}}}{y}"
    for formula in (annotated, nested):
        try:
            math = ET.fromstring(bookmath.to_mathml(formula, display=True))
            ns = {"m": "http://www.w3.org/1998/Math/MathML"}
            labels = math.findall('.//m:munder[@accentunder="false"]', ns)
            if len(labels) != 1 or labels[0][0].tag != '{' + ns['m'] + '}munder':
                issues.append("underbrace annotation is not below its brace")
            elif len(labels[0].findall('.//m:mtable/m:mtr', ns)) != 2:
                issues.append("underbrace annotation lost its two lines")
            if formula == annotated:
                words = "".join(math.itertext()).replace(chr(0xA0), " ")
                if not all(label in words for label in ("first line", "second line")):
                    issues.append("underbrace annotation lost its explanatory text")
        except Exception as exc:
            issues.append(f"annotated math projection failed: {exc}")
    for malformed in (r"\substack x", r"\substack{a\\}", r"\substack{a\\b"):
        try:
            bookmath.to_mathml(malformed)
        except bookmath.MathError:
            pass
        else:
            issues.append(f"malformed stack accepted: {malformed}")
    # Transition definitions must retain their row/column structure in both
    # editions; silently flattening alignment would change how readers parse them.
    aligned = (r"\begin{aligned}"
               r"\delta(\mathrm{IDLE},\mathrm{start}) &= \mathrm{RUNNING},\\"
               r"\delta(\mathrm{RUNNING},\mathrm{finish}) &= \mathrm{DONE},\\"
               r"\delta(\mathrm{RUNNING},\mathrm{fail}) &= \mathrm{FAILED}."
               r"\end{aligned}")
    try:
        math = ET.fromstring(bookmath.to_mathml(aligned, display=True))
        ns = {"m": "http://www.w3.org/1998/Math/MathML"}
        table = math.find('.//m:mtable', ns)
        rows = [] if table is None else table.findall('m:mtr', ns)
        if table is None or table.attrib.get('columnalign') != 'right left':
            issues.append("transition equations lost alignment at the relation")
        if len(rows) != 3 or any(len(row.findall('m:mtd', ns)) != 2 for row in rows):
            issues.append("transition equations lost their three rows and two columns")
        words = "".join(math.itertext())
        if not all(word in words for word in ('δ', 'IDLE', 'start', 'finish', 'fail', 'DONE', 'FAILED')):
            issues.append("transition equations lost an event or state")
    except Exception as exc:
        issues.append(f"aligned math projection failed: {exc}")
    for malformed in (r"\begin{aligned}a&=b", r"\begin{aligned}a&=b\end{array}",
                      r"\begin{aligned}a&\\b&=c\end{aligned}",
                      r"\begin{aligned}a&=b\\c\end{aligned}", r"a&=b"):
        try:
            bookmath.to_mathml(malformed)
        except bookmath.MathError:
            pass
        else:
            issues.append(f"malformed alignment accepted: {malformed}")
    if issues:
        return FAIL, issues
    if not shutil.which("lualatex"):
        return SKIP, ["LuaLaTeX absent; MathML checks passed, native print probe requires TeX Live 2025"]
    build = load("native_math_probe_latex_build", pathlib.Path(ROOT) / "tools" / "latex_build.py")
    output = pathlib.Path(ROOT) / "book" / "latex" / "build"
    output.mkdir(parents=True, exist_ok=True)
    probe = output / "math-vocabulary-probe.tex"
    probe.write_text("\\documentclass{article}\n\\usepackage{amsmath,amssymb}\n"
                     "\\begin{document}\n"
                     + "\n".join("$\\" + name + "$\\par" for name in sorted(mappings))
                     + "\n" + "\n".join(r"\[" + expr + r"\]" for expr in (annotated, nested, aligned))
                     + "\n\\end{document}\n")
    try:
        build.compile_tex(probe)
    except Exception as exc:
        return FAIL, [f"native math vocabulary failed strict LuaLaTeX compilation: {exc}"]
    return PASS, []


def check_governed_literal_source_scope():
    """The governed-literal-leak gate polices the AUTHORED surface, and LaTeX escaping cannot hide a literal
    from it.

    THE DEFECT CLASS THIS PINS. The gate once globbed `book/part*/*.md` — the GENERATED compatibility
    projection. That cost it two ways at once. It could not see a literal typed into a `.tex` manuscript,
    and the appendix chapters sat outside the glob entirely, so two thirds of the real sites were invisible;
    and what it did report named a Markdown line nobody can fix in place, because the next
    `tools/mage_latex.py sync` overwrites it. Separately, `56\\%` and `56%` are one literal and only the
    unescaped spelling matched, so the one appendix the ledger cares most about reported clean.

    TWO HALVES, because either alone re-admits the bug. SCOPE: the scanned set is derived from
    `book/latex/native-sources.json`, so a declared source is in scope and a declared projection is not —
    a future hardcoded glob fails here. NORMALIZATION: a synthetic corpus of authored-LaTeX lines, each row
    naming the literals the gate must find. Rows marked `naive_blind` must ALSO prove that matching the raw
    line misses them, so a corpus the pre-fix normalizer would have passed cannot masquerade as a pin — the
    same control the figure-geometry corpus uses. Both directions are asserted: an already-governed site
    (`\\magevalue{…}`, `{{token}}`, a percent-encoded `\\href` marker) must stay silent, a non-rendering `%`
    comment must stay silent, and a rendering `% <!-- point: … -->` gloss must NOT, since three real
    findings live in one."""
    import lint_governed_literal_leak as gll  # noqa: E402 — path set above; the ledger-leak gate

    issues: list[str] = []

    # --- SCOPE: derived from the manifest, source side only.
    sources = gll.native_sources()
    scanned = dict(gll.authored_files())
    for src in sources:
        if scanned.get(src) != "tex":
            issues.append(f"declared LaTeX source {src} is not scanned — the gate has drifted back onto a "
                          "hardcoded glob; derive the set from book/latex/native-sources.json")
    for projection in set(sources.values()) & set(scanned):
        issues.append(f"generated projection {projection} is scanned — a finding there names a line the "
                      "next `tools/mage_latex.py sync` overwrites; scan its LaTeX source instead")
    # The hand-authored appendix Markdown has NO LaTeX source, so nothing else can police it.
    for authored in ("book/appendix-fills/product/pdf-model.md", "book/appendix-notes/mutator-stamps.md"):
        if scanned.get(authored) != "md":
            issues.append(f"hand-authored {authored} is not scanned — it has no LaTeX source, so dropping "
                          "the Markdown scan entirely would leave it ungoverned")

    # --- NORMALIZATION: (label, authored LaTeX line, literals the gate must find, naive_blind)
    deny, _owner = gll.build_denylist_with_owners()
    ordered = sorted(deny, key=len, reverse=True)
    # Exercise the live ledger without freezing the study's endpoint in a normalization test.
    # Positive expectations still fail if these metrics stop entering the denylist.
    metrics = gll._load_json("metrics.json")
    production_lines = metrics["seip_prod_loc"]
    support_ratio = metrics["seip_support_ratio"]

    def literals_in(text: str) -> list[str]:
        found: list[str] = []
        for literal in ordered:
            if literal in found or any(literal in f and literal != f for f in found):
                continue
            if gll._find_raw(literal, text):
                found.append(literal)
        return sorted(found)

    corpus = [
        # The measured blind spot: the ledger's own percentages are all written `\%`.
        ("escaped percent", r"The unmodeled surface fell to 56\% on the first run.", ["56%"], True),
        ("escaped percent, decimal", r"Ninth & 7.89\% & Remaining orphan surface was small \\",
         ["7.89%"], True),
        # `\$` reads as a blind spot and is not one: the lookbehind admits a backslash, so this matched
        # before the normalization too. Kept as a row so a tightened lookbehind cannot silently hide it.
        ("escaped currency", r"Manual remediation & $\approx$ \$20,000 faculty labor \\",
         ["$20,000"], False),
        ("thin-space thousands separator", r"churn reached 371\,855 lines", ["371,855"], True),
        ("non-breaking space in a multi-word literal",
         r"the fleet landed 208~commits carrying a paired tag", ["208 commits"], True),
        ("unicode minus survives", "net motion of −173 lines across 63 commits",
         ["63 commits", "−173 lines"], False),
        ("plain literal, no escape", r"exceeded 1,000 commits per week", ["1,000"], False),
        # Already governed — the gate must stay silent on all three marker spellings.
        ("already macro'd (LaTeX marker)",
         r"a course costs \magevalue{diy_cost_per_course} to remediate by hand", [], False),
        ("already tokenized (Markdown marker)", r"a course costs {{diy_cost_per_course}}", [], False),
        ("percent-encoded href marker",
         r"\href{\%7B\%7Bcommits_per_week\%7D\%7D}{the rate} held steady", [], False),
        # Comments: the non-rendering ones are not prose; the structured decorators are.
        ("non-rendering comment", r"% TODO revisit the 491,090 production-line figure", [], False),
        ("non-rendering trailing comment", r"\item A row.  % the 491,090 figure is stale", [], False),
        ("rendering point gloss",
         f"% <!-- point: s | The snapshot contains {production_lines} production lines. -->",
         [production_lines], False),
        # Discrimination: a prose numeral that is not a governed value must not fire.
        ("superstring guard", r"a 156\% increase and a 1,500,000 total", [], False),
        ("ungoverned math percentage", r"\(0.99^{3} \approx 97\%\) for three features", [], False),
        ("governed ratio typeset in math", rf"the ratio reached \({support_ratio}\) at the endpoint",
         [support_ratio], False),
        # A SECTION LOCATOR is a cross-reference, never a measured quantity. Once a one-decimal value enters
        # the ledger, every `§N.M` in the manuscript becomes a candidate — `support_ratio_rounded` landing as
        # `3.5` immediately produced a finding on the `§3.5` inside a rendering `point:` gloss. The second
        # row is the one that matters: the narrowing must drop the LOCATOR, not suppress the whole line.
        # Both rows use the current governed ratio; if it leaves the denylist the positive row fails
        # loudly rather than going vacuously green.
        ("section locator is not a value", f"the control portfolio is deferred to §{support_ratio}.", [], False),
        ("locator does not mask a real leak on the same line",
         f"see §{support_ratio}; the ratio reached {support_ratio} at the endpoint",
         [support_ratio], False),
    ]
    for label, line, expected, naive_blind in corpus:
        got = literals_in(gll._latex_to_scannable(line))
        if got != sorted(expected):
            issues.append(f"governed-literal normalization [{label}]: found {got}, expected "
                          f"{sorted(expected)} in {line!r}")
        if naive_blind and literals_in(line) == sorted(expected):
            issues.append(f"governed-literal normalization [{label}] is not a pin: matching the RAW line "
                          "already finds these literals, so the row cannot catch a lost normalization")

    # --- An already-governed site is silent BY CONSTRUCTION. The three corpus rows above pass even with
    # marker-blanking removed, because no token name happens to spell a denylisted literal — so they pin
    # an accident of naming rather than the property. Assert the blanking itself.
    for marker in (r"\magevalue{diy_cost_per_course}", "{{diy_cost_per_course}}"):
        scannable = gll._latex_to_scannable(f"a course costs {marker} to remediate by hand")
        if "diy_cost_per_course" in scannable:
            issues.append(f"governed-literal normalization: {marker} survives into the scanned text — an "
                          "already-governed site stays silent only while no token NAME spells a "
                          "denylisted literal; blank the marker instead of relying on that")

    # --- A code listing shows values as examples, and line numbers must survive the blanking.
    with tempfile.TemporaryDirectory() as tmp:
        probe = os.path.join(tmp, "listing.tex")
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("Prose carrying 1,000 commits per week.\n"
                     "\\begin{verbatim}\n"
                     "support_loc = 1,501,907\n"
                     "\\end{verbatim}\n"
                     "Prose carrying 56\\% of the surface.\n")
        scanned_lines = {no: text for no, text in gll.scannable_lines(probe, "tex")}
        if literals_in(scanned_lines.get(1, "")) != ["1,000"]:
            issues.append("governed-literal listing probe: prose before a verbatim block was not scanned")
        if literals_in(scanned_lines.get(3, "")) != []:
            issues.append("governed-literal listing probe: a value INSIDE \\begin{verbatim} was scanned — "
                          "a listing shows values as examples, not as claims")
        if literals_in(scanned_lines.get(5, "")) != ["56%"]:
            issues.append("governed-literal listing probe: line 5 lost its literal — either the verbatim "
                          "blanking shifted the line numbering or the escaped percent stopped matching")

    return (FAIL if issues else PASS), issues
