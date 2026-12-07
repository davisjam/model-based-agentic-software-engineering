# Chapter 1 citation audit — before citation additions

2026-12-06. Audited after the prose copyedit, before inserting its new citations. Live baseline 83d485db0 contains 14 distinct cited works; the prose draft adds the two existing engineering-judgment sources, for 16.

The primary local evidence is the Handbook's individual Engineering, Process, Requirements, Specification, Architecture, Design, and Validation chapters, together with their corresponding Act I course pages and annotated readings. These supply claims and reading guidance, not automatic authority for the book's original synthesis. Existing bibliography metadata is reused where the work is already present.

| Section | Claim and current coverage | Sources recovered / gap | Planned location and wording |
|---|---|---|---|
| Opening | General disciplinary vocabulary; Sommerville and INCOSE | Adequate survey coverage | Retain both; no additional citation on the author's chapter purpose. |
| 1.1 | Engineering judgment; Petroski and Swenson. Activities/lifecycle; ISO15288. Process; Sommerville | Course Process recovers Royce, Parnas–Clements, Agile Manifesto, Beck XP; Handbook recovers Boehm–Turner. These distinguish iteration from an inflexible waterfall caricature. | Cite iteration paragraph (Parnas–Clements), name-linked Waterfall/Agile citations and change-cost question (Boehm–Turner). Cite Beck on incremental practice. Leave informed-control definition and authority synthesis as author's formulations. |
| 1.2 | Elicitation/negotiation; Nuseibeh–Easterbrook. Continuing requirements work; ISO29148 | Handbook and course recover Kostova service-canvas case; quality model lacks a disciplinary reference | Add Kostova where stakeholders' accounts can be incomplete. Add ISO25010:2023 to functional/quality distinction. Keep candidate/accepted requirement and consequentiality definitions uncited as synthesis; Fairbanks may support risk-sensitive attention, not this exact definition. |
| 1.3 | Requirements/environment/specification; Zave–Jackson | Course A-7E specification exemplifies implementation freedom; Meyer supplies contracts; specification-with-environment has compositional literature | Add Meyer to division of product/environment responsibilities. Add A-7E citation to preserve choices. Keep three-way unknown/tacit/free distinction and sorting example as author's exposition. |
| 1.4 | Architecture; Bass/Fairbanks. Refinement; Wirth | Handbook/course recover Parnas decomposition, ATAM, Parnas–Clements; existing bibliography has Reeves | Add Parnas to choosing responsibilities/coupling, ATAM to interaction tradeoffs, Parnas–Clements to reopening earlier design, Reeves to programming as design decisions. No claim that these works originate the author's architecture/design wording. |
| 1.5 | V&V NASA; assurance ISO15026/GSN | Handbook validation and course readings recover Google testing scopes, oracle problem, Leveson; compositional explanation warrants Abadi–Lamport | Add Winters to local vs assembled software evidence, Abadi–Lamport to composition from explicit assumptions, Barr to shared mistaken test oracle, Leveson to consequences/acceptance. No citation presented as origin of the four evidence scopes, which remain the author's arrangement. |
| 1.6 | Gotel–Finkelstein only | Add Ramesh–Jarke reference models/link semantics and Cleland-Huang et al. maintenance/impact analysis | Cite typed forward/reverse links and maintained changing networks. Keep concrete illustrative graph and completeness argument as author's exposition. |
| Summary | Restates chapter | No new literature needed | No citations added. |

## Additional sources and verification

- ISO/IEC25010:2023 official ISO record https://www.iso.org/standard/78176.html establishes product-quality characteristics for specification, measurement, and evaluation. Does not establish the book's definition of consequentiality.
- Abadi and Lamport, *Composing Specifications* (1993), author/institution record https://www.microsoft.com/en-us/research/publication/composing-specifications/ discusses environment assumptions and system guarantees. Use only for compositional reasoning, not blanket correctness of arbitrary products.
- Ramesh and Jarke (2001), primary author manuscript https://csis.pace.edu/~marchese/CS775/Papers/Ram_Jar.pdf: link types and reference models for development tasks. Publication DOI10.1109/32.895989; manuscript is May1999, cite final2001 publication.
- Cleland-Huang, Gotel, Hayes, Mäder, Zisman (2014), author-hosted manuscript https://www.patrickmaeder.de/pdf/ICSE14_clelandHuangEtAl_TraceabilityTrendsDirections.pdf: maintaining and using trace networks, querying, visualization, change. Cite ICSE2014 publication.

## Scope decisions

Do not add Simon, Koen, Salado, EARS, Liskov, Hoare, additional architecture histories or standards merely to meet a count. Their potential relevance is real, but the shortened chapter does not make every claim those sources could support. Do not turn the chapter into a literature review. Add citations to existing sentences; reserve new wording for accurate attribution if needed. Do not attribute the informed-control definition, consequentiality definition, three meanings of unspecified choice, evidence-scope taxonomy, or MAGE constructs to antecedents.

## Reproducible local provenance (follow-up inventory)

Repository root: `/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog`.

These are the actual topic files inspected, not an assertion that every linked reading or slide deck was opened. Inspection comprised topic prose where relevant, citation locations, and annotated reading lists; the Validation evidence-strength subsection received a further close read for the follow-up audit.

| Local path relative to repository root | Material used |
|---|---|
| `handbook/chapters/00-software-engineering.tex` | Software's changeability, realization and responsibility; readings. |
| `handbook/chapters/01-process.tex` | Process reading annotations: Royce, Beck, Agile, Sommerville, Boehm–Turner. |
| `handbook/chapters/04-requirements.tex` | Discovery/commitment, stakeholder perspectives and service-canvas example (especially lines145–215); readings. |
| `handbook/chapters/05-specification.tex` | Environment/product responsibilities, underspecification and A-7E example; readings. |
| `handbook/chapters/06-architecture.tex` | Architectural questions, views and evaluation; source/citation sites and reading annotations. |
| `handbook/chapters/07-design.tex` | Design iteration, explicit reasoning; source/citation sites and Parnas–Clements reading annotation. |
| `handbook/chapters/08-validation.tex` | Validation mechanisms/oracles (approximately465–550), evidence strength and detection/coverage/independence (550–662), reading annotations. |
| `course/lectures/act-1-foundations/01-engineering-and-genai/index.md` | Brooks/MAGE reading annotations; no added Brooks citation because revised Chapter1 does not develop that argument. |
| `course/lectures/act-1-foundations/02-software-process/index.md` | Full opening reading annotations: Royce, Brooks, Beck, Agile, Scrum, critique. |
| `course/lectures/act-1-foundations/04-requirements/index.md` | Nuseibeh, Patton, Kostova reading annotations and engineering-question organization. |
| `course/lectures/act-1-foundations/05-specification/index.md` | Zave–Jackson and A-7E reading annotations; allocation of responsibilities and useful freedom. |
| `course/lectures/act-1-foundations/06-architecture/index.md` | Fairbanks, Kruchten, scenario analysis, ATAM, practitioner study annotations. |
| `course/lectures/act-1-foundations/07-design/index.md` | Parnas–Clements and Google design-doc annotations; design reasoning and iteration. |
| `course/lectures/act-1-foundations/08-validation/index.md` | Winters testing/review scopes, vigilance, fuzzing, differential testing, model-checking annotations. |
| `book/references.bib` | Existing keys and metadata, searched before proposing any new key. |
| `book/latex/sources/part1/*.tex` | Claim-by-claim placement and comparison against the revised prose. |
| `book/latex/sources/frontmatter/0.4-the-books-language.tex` | Engineering-judgment terminology and its existing Petroski/Swenson citations. |

No claim is made to have read every Handbook topic in full or every linked external reading. The audit follows the relevant passages and annotations. The independent primary-source checks listed above verify the additional works rather than treating course annotations as sufficient evidence for new bibliographic facts.

## Follow-up: evidence adequacy

# Evidence-adequacy citation follow-up

No handed-off manuscript source changed.

Recommend one additional citation, **Littlewood and Strigini (1993)**, for the representativeness sentence in §1.5:

```latex
Representativeness asks whether workloads, users, and operating conditions resemble those for which confidence is needed~\citep{littlewood1993dependability}.
```

Keep Barr at the paragraph's final sentence concerning tests sharing a mistaken interpretation. Littlewood–Strigini supplies a foundation for inferring operational dependability from testing, including the operational distribution and limits of combining evidence; Barr supplies the oracle connection. Do not cite either as the origin of the author's four-part taxonomy. This placement requires no additional prose and would bring Chapter1 to35 distinct works.

Verified primary records:

- Author institution metadata: https://openaccess.city.ac.uk/id/eprint/1251/ — authors, title,1993, CACM36(11),69–80, DOI10.1145/163359.163373.
- Author-hosted manuscript: https://www.csr.city.ac.uk/people/lorenzo.strigini/ls.papers/CACMnov93_limits/CACMnov93.pdf — p5 explicitly connects predicting operational reliability with representative operational inputs; §4.4 treats combining different evidence sources.
- Author publication page: https://www.staff.city.ac.uk/~sm377/ls.papers/CACMnov93_limits/ .

The repository download encountered access denial, but the author's primary manuscript was available through indexed page passages, and the university publication record independently confirms metadata. The recommendation is confined to the representativeness claim actually verified.

Goodenough–Gerhart1975 is a defensible additional ancestor for coverage versus adequate test selection, but not necessary here: adding it as well would expand the reference apparatus beyond this paragraph's immediate need. It does not independently establish the author's combined coverage/detection/representativeness/independence framework.

```bibtex
@article{littlewood1993dependability,
  author = {Littlewood, Bev and Strigini, Lorenzo},
  title = {Validation of Ultrahigh Dependability for Software-Based Systems},
  journal = {Communications of the ACM},
  volume = {36},
  number = {11},
  pages = {69--80},
  year = {1993},
  doi = {10.1145/163359.163373},
  url = {https://openaccess.city.ac.uk/id/eprint/1251/}
}
```

## Implemented result

35 distinct references; five new shared-bibliography entries. New citations attach to existing explanations.
