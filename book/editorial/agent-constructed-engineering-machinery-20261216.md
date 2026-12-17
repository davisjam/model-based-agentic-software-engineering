# Agents constructing engineering machinery — approved implementation

Status: approved prose applied on December 16, 2026. Sources were checked against Specular v3, AutoSOUP v1, and the primary literature below. A focused Fable review checked placement and technical scope.

## Landed changes

- Chapter 3, **Constructing Models with Agents**: appended the literature pointer (SpecGen, Specular, AutoSOUP) and a forward reference to the Chapter 7 research passage.
- Chapter 3, the ownership model: connected purposeful reduction to tractable exploration, pointing to Chapter 4's existing treatment.
- Chapter 4, **Commodity Intelligence and Formal Methods**: expanded the second paragraph to explain the complementary work of agents constructing abstractions and checkers exploring their state spaces. The finite-state qualification, counterexample explanation, deductive-verification example, and surrounding treatment are preserved.
- Chapter 7, **Constructing the Engineering Machinery**: inserted an unnumbered heading between the P4 experiments and Engineering Routing. Four paragraphs connect construction and maintenance research, human informed control, the broader modeling repertoire, and potentially reinforcing economics.

## Final editorial decisions

The Chapter 7 methodological paragraph uses the author's final revision: model-construction research should assess what representations enable engineers to understand and decide, as well as their contribution to automated realization and evaluation. It recalls Chapter 6's software factories as arrangements in which models participate in production and evaluation, then points to Chapter 8 without duplicating its discussion of professional competence. The Chapter 6 support is particularly concrete in Inside the Factory: Engineering Models; Requirements and Engineering Traceability; The Joins; and Computation Declarations Shared by Execution and Analysis. The approved broad Chapter 6 reference covers these complementary sites without adding a chain of subsection pointers. Individual analytical models can remain machine-facing; the passage concerns an engineering environment that serves the engineer.

Specular and T2C substantiate particular capabilities in the first literature paragraph. The following methodological argument does not interrupt itself with tool names or repeat the book's established distinctions about authority. Requirements-traceability research supplies one narrowly cited example beyond formal behavioral models. No tool's component results are presented as evidence of a complete MAGE environment or of economic reinforcement.

The economic paragraph uses the approved formulation beginning “These economic changes may reinforce one another,” and explicitly identifies lifecycle costs and demands on human judgment as research concerns. No additional Preface, Chapter 5, or Chapter 8 passage is introduced.

Canonical text lives in:

- `book/latex/sources/part3/3.2-constructing-and-using-engineering-models.tex`
- `book/latex/sources/part3/3.4-behavioral.tex`
- `book/latex/sources/part4/4.2-governance-mechanisms.tex`
- `book/latex/sources/part7/7.4-research-agenda.tex`

The replaced Chapter 4 paragraph is preserved in the cutting room floor.

## Primary-source leads and precise uses

These are targeted readings, not a systematic literature review. Bibliographic identities and the relevant claims were checked against primary papers or publisher/author records. No new keys have been inserted into `book/references.bib`.

| Source | What it supports | Scope and concrete follow-up |
|---|---|---|
| Ernst, Cockrell, Griswold, and Notkin (ICSE 1999), *Dynamically Discovering Likely Program Invariants to Support Program Evolution*. [Author PDF](https://homes.cs.washington.edu/~mernst/pubs/invariants-icse99.pdf), [DOI](https://doi.org/10.1145/302405.302467). | Recovery of implicit program properties predates foundation models. | Introduction and §3 explain inference from execution traces. Treat the results as likely properties conditional on observed executions. Neither inference nor prevalence establishes authority. Use one historical citation, not a Daikon tutorial. |
| Ma et al. (ICSE 2025), *SpecGen: Automated Generation of Formal Program Specifications via Large Language Models*. [Paper](https://arxiv.org/html/2401.08807v5), [published DOI](https://doi.org/10.1109/ICSE55347.2025.00129). | Agent-assisted specification construction, supported by verification feedback and mutation. | Read §III for inputs and generated artifacts; §V-D for the separate semantic-quality study. The latter assesses descriptions of program behavior, not satisfaction of independently elicited stakeholder needs. Use the published identity rather than the 2024 preprint date. |
| Ouyang et al. (EuroSys 2025), *Multi-Grained Specifications for Distributed System Model Checking and Verification*. [Author PDF](https://tianyin.github.io/pub/mspec.pdf), [DOI](https://doi.org/10.1145/3689031.3696069). | Composing different abstraction granularities to examine changes while controlling state-space growth. | Abstract and design/evaluation describe fine-grained changed modules and coarser unchanged modules, preserving interactions. Follow §3.5.3 for model/code action mappings. This is a non-agentic antecedent for the modeling problem, not evidence that an agent independently solved it. |
| Hackett and Beschastnikh (OOPSLA 2025), *TraceLinking Implementations with Their Verified Designs*. [Author PDF](https://www.cs.ubc.ca/~bestchai/papers/oopsla25-trace-link.pdf), [DOI](https://doi.org/10.1145/3763128). | Automating correspondence evidence through execution traces. | The implementation is for PGo, compiling Modular PlusCal to TLA+ and Go. Follow the trace mapping and validation design if adding a maintenance sentence. Observed trace validation does not prove universal conformance of arbitrary handwritten code. Useful handoff evidence; no need to name it in the short book addition. |
| Lou et al. (OSDI 2025), *Deriving Semantic Checkers from Tests to Detect Silent Failures in Production Distributed Systems* (T2C). [Publisher and BibTeX](https://www.usenix.org/conference/osdi25/presentation/lou), [PDF](https://www.usenix.org/system/files/osdi25-lou.pdf). | Existing tests can supply knowledge from which static/dynamic analysis derives runtime semantic checkers. | This is a concrete precedent for reusing engineering knowledge in continuing evaluation. It is not an LLM system. §8 identifies reliance on useful assertions and generalizable preconditions, plus inaccuracies from analysis heuristics. Do not describe runtime detection alone as admission enforcement. |
| Amusuo et al. (2026), *AutoSOUP: Safety-Oriented Unit Proof Generation for Component-level Memory-Safety Verification*. [Primary record](https://arxiv.org/abs/2605.10712), DOI `10.48550/arXiv.2605.10712`. | Property-oriented construction of verification artifacts, combining deterministic synthesis and bounded uses of language models. | §4.1 defines choices of scope, loop bounds, and environment models. Guarantees are conditional on these choices. §5.2 gives API cost observations, not a complete lifecycle or human-cost comparison. §6.1 supplies application directions; distinguish them from measured deployment. No numerical cost claim is needed here. |
| Cheng et al. (2026), *Specular: Push-Button Model Checking of Real-World Systems*, **v3, December 12**. [Primary record](https://arxiv.org/abs/2607.25333v3), DOI `10.48550/arXiv.2607.25333`. | Integrates property-guided abstraction, model checking, code-level validation, and reuse across revisions. | Read §4.2 for scenario models; §6.2 for CI reuse; §8 for reported industrial uses, including inferred invariants used as runtime checks. §9 explains evolving scaffolding. Treat industrial cases as the authors' reports. Do not mix this revision with the older *Specula* title/results. It demonstrates capabilities, not the entire proposed economic feedback. |

### Additional lead beyond formal behavioral models

**Hey, Fuchß, Keim, and Koziolek, “Requirements Traceability Link Recovery via Retrieval-Augmented Generation,” REFSQ 2025, pp. 381–397.** [Final publication record](https://publikationen.bibliothek.kit.edu/en/1000179817), DOI `10.1007/978-3-031-88531-0_27`; [open manuscript](https://publikationen.bibliothek.kit.edu/1000178589/156854596).

This gives the generalizing sentence an independently grounded follow-up: recover explicit links between requirements using retrieval and language models. The evaluation concerns link-recovery precision/recall on benchmark datasets, not longitudinal maintenance savings or autonomous authorization. Before inserting a citation, examine which relationships were recovered, how ground truth was established, and the human review needed before using links for change impact. The inspected results are mixed across datasets; do not summarize this as solved traceability.

The same group's [ArDoCo research page](https://mcse.kastel.kit.edu/projects_ardoco.php) identifies **LiSSA** and **ExArch** as further architecture/documentation/code-tracing leads. These were identified from the group's project description, not evaluated in depth here. Retrieve their individual papers before making claims about architectural recovery, semantic drift, or maintenance. This is a focused next search; do not add a broad catalogue of AI documentation tools.

### Boundary evidence if further elaboration is needed

Fonseca et al., *An Empirical Study on the Correctness of Formally Verified Distributed Systems* (EuroSys 2017), [paper](https://6826.csail.mit.edu/2020/papers/empirical-study.pdf), DOI `10.1145/3064176.3064183`, investigates failures involving assumptions at verified/unverified boundaries. It supports paying attention to assumptions and correspondence. It does not undermine formal verification or show that all generated evidence is untrustworthy. The current Chapter 4 already teaches this distinction; cite only if the implementation adds a substantive claim needing it.

## Guidance for subsequent research

1. The approved prose is landed in canonical LaTeX. Markdown chapter files are generated views. Preserve resolved cross-reference labels in further edits.
2. Import bibliography records from primary publication records and deduplicate existing entries. Proposed short names above are editorial handles, not asserted existing keys.
3. Keep candidate recovery, authoritative requirements, model conformance, and actual enforcement distinct. A tool that revises inferred properties to match code does not thereby demonstrate preservation of established requirements.
4. For any expansion, record the input artifact, produced model/check, independent evaluation, human contribution, and reuse/maintenance evidence. These identify what the work actually contributes to MAGE.
5. To test the reinforcing relationship, build on the existing P3/P4 designs: compare agent-assisted machinery construction with the relevant existing practice over repeated changes; count construction, adequacy review, correction, maintenance, accepted delivery, and human attention. Do not infer economic reinforcement from bug counts, token shares, or successful artifact generation alone.
6. Keep the main-text citation set small. Ouyang and TraceLink remain adaptation leads; the traceability paper is cited narrowly for requirements-link recovery. No tool leaderboard or historical survey.
7. Preserve the latest screenshot's generalization beyond formal behavioral models. If further evidence is wanted, prioritize an inspectable model, recovered trace graph, or executable checker over generic question-answering about code.
8. After approval and landing, synchronize generated views and inspect the expanded inset's pagination. Rebuild only when requested or as part of the agreed landing/build cycle. This proposal changes no manuscript source and makes no publication claim.

Bibliography maintenance: replaced the obsolete, unused `arxiv-2605-10712` placeholder (incorrect title and group author) with the verified AutoSOUP record; no manuscript citation used the retired key.
