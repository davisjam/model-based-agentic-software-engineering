# Engineering foundations integration — 2026-12-06

## Editorial scope

Applied the four author-supplied editorial packets in sequence. The later placement decision controls: **Engineering is Chapter 1**, before *The New Engineering Problem*. Former Chapters 1–7 become Chapters 2–8; their established titles and argument remain. The Conclusion follows Chapter 8.

The new chapter develops requirements, consequentiality, specification and environmental assumptions, architecture/design/realization, verification and validation, assurance and acceptance, and traceability. Seven grouped definitions and four new figures support the exposition. The existing acceptable-realizations figure moves here from Modeling. The engineering activities figure describes logical relationships without prescribing their chronological order.

## Reorganization and propagation

- Preface and reading guide introduce the new sequence; the book map and all eight chapter navigation strips follow it.
- The New Engineering Problem now begins from established engineering responsibilities rather than reteaching them. Its account of delegation remains the transition into MAGE.
- Modeling connects each representation to the requirements and decisions that justify it. Specification, degrees of freedom, and foundational engineering distinctions move to Chapter 1.
- Alignment distinguishes requirement adequacy, specified obligations, evaluation evidence, and enforced admission. The assurance-case primer moves to Chapter 1.
- MAGE in Motion adds the first-person requirements/traceability episode, including the discovery that an apparent missing requeue control already existed in several models.
- Factory capability, theory, professional implications, and existing blueprints receive targeted requirements-facing connections. The theory still distinguishes faithful production from the adequacy of the requirements themselves. No ninth blueprint is added.
- Native LaTeX, compatibility projections, chapter identities, symbolic references, index terms, web navigation, PDF bookmarks, split-edition discovery, figure registries, and reviewed typography follow the eight-chapter structure.

Substantive removals and consolidations are preserved with source provenance in [the cutting room floor](cutting-room-floor.md). This integration does not discard the archived source passages.

## Evidence

Private evidence is preserved under the ignored directory `book/data/local-evidence/requirements-foundations-20261206/`. `manifest.json` records copied source paths, revisions, working-tree status, and hashes. `records/RF-01.md` distinguishes implementation definitions, historical field notes, proposals, and newly recorded executions. Manuscript claims carry private editorial references to that record.

The preserved evidence supports typed requirement records, selected structural checks, and review fingerprints. It does not support a claim of automatic requirements validation or complete end-to-end traceability. The historical sequence and current mechanisms were reconciled before writing: the current requirements lint resolves selected references, whereas verifier/enforcer references receive presence checks. The reverse family analysis remains a recorded analysis rather than a standing gate. Direct evidence-refresh checks pass for 22 requirement rows and 41 scoped tests; these are checks of the requirements machinery, not product acceptance tests.

## Verification and size

The assembled book is **328 PDF pages**, compared with 308 before this change (**net +20 pages**). Engineering occupies **13 pages** (printed pages 1–13), within the 11–13 page target and below the 14-page ceiling. Its gross addition is 13 pages; changes elsewhere, including front matter, the empirical integration, appendices, and references, add a net seven pages. The net increase exceeds the packet’s provisional 9–16 page estimate; the chapter itself meets its page budget.

Using the repository’s word-count convention:

| Portion | Words |
|---|---:|
| New Chapter 1: Engineering | 4,361 |
| Book body, including front/back matter | 91,151 |
| Appendices | 21,893 |
| Full book | 113,044 |
| Change from the 105,185-word baseline | +7,859 |

The full text is 3,044 words above the repository’s 110,000-word recommendation. No unrelated cuts were made to meet that soft target.

Validation completed: 159 native-source/projection pairs checked with no stale projections; 269 source files checked with no dangling references; strict MkDocs build; two web emits byte-identical across 106 files; 23 focused chapter/navigation/PDF-structure tests; caption checks; and visual inspection of every new-chapter page and the revised reading-guide layout. The four new diagrams and eight chapter navigation strips pass the registered typography and geometry checks. The short insets remain together on a page.

The full-book PDF passes its blocking structure, numbered-bookmark, clickable-diagram-link, file-size, monochrome, chapter-opener, native-inset, and blank-page checks. Its 60 numbered section bookmarks and 27 clickable diagram regions are verified. The bottom-margin audit reports only the existing cover imprint. The contents and reading guide were adjusted to accommodate the added chapter. A cited-caption regression exposed a gallery citation-link defect; captions now use the source section’s citation numbering and link to that section’s bibliography. EPUB validation passes. All 14 standalone PDFs pass. Each was rebuilt during this integration; the final refresh rebuilt front matter and the Engineering excerpt and verified/reused the remaining excerpts against unchanged input hashes. The Engineering excerpt is 16 pages including its cover and references; its chapter text occupies 13 pages in the full book.
