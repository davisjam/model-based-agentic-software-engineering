# Supplemental Review C: cumulative rhetorical structure

**CLOSED supplemental pass. All S proposals are deferred; no further rhetorical subtraction is recommended for this review. No supplemental manuscript edits applied.** Read with `review-c-occurrence-map-20261215.md` and its machine-readable ledger. C01–C18 are now landed by root, with the latest user wording for C16/C17. The progressive-determination recast and Evaluating Engineering Models heading are also landed. The final approved C38/C39/C41 revisions are now applied; fresh-PDF acceptance remains with the author. This document uses new S identifiers and does not infer any absent C20–C43 proposal.

## Assessment after the approved changes

The approved changes improve the most conspicuous repeated endings, especially the §4.2 captions. They leave the engineering explanations intelligible. The cumulative problem is narrower than a tally of negative constructions suggests: model scope, authority, oracle adequacy, observation coverage, and enforcement are separate problems that need separate explanations. Removing them wholesale would teach an inaccurate method. The remaining useful changes are a few transitions and paragraphs that repeat an already-established defense before doing their next job.

Chapter 3 generally advances from attributes and reduction to construction, semantic meaning, specific models, and connected representations. The densest general qualification occurs around the semantic-commitment transition and the handoff to maintaining correspondence. Chapter 4 accumulates necessary boundaries more heavily because it compares evidence, enforcement, coverage, and autonomy. Its technical examples earn most of that density. The strongest remaining generic ending is in the failure-response example (S04); S03 and S05 are optional paragraph recasts that preserve their full technical work.

The revised Evaluating Engineering Models heading correctly names an activity. Keep the Brooks allusion and the concrete wrong-scope, wrong-authority, omitted-distinction and wrong-assumption examples beneath it. Do not delete the final fitness-for-use callback merely because §1.5 introduced validation: here the engineering object is the model. Similarly, keep the three-relations preview in §4.1; it frames a genuinely new distinction instead of apologizing for the previous chapter.

## Proposed copy

### S01 — Deferred optional proposal

Source: [book/latex/sources/part3/3.2-constructing-and-using-engineering-models.tex:146](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part3/3.2-constructing-and-using-engineering-models.tex:146)

**Current paragraph**

> Increasing semantic commitment need not change when the engineering decision is made; it changes how much of that decision later reasoners and tools must reconstruct. The choice also has consequences for Alignment. A representation with sufficiently defined semantics may allow us to derive implementation artifacts and checks mechanically, rather than ask an engineer or agent to interpret its meaning each time. \autoref{4.2-governance-mechanisms:heading:semantic-commitment-and-mechanization} examines this opportunity.

**Proposed paragraph**

> With greater semantic commitment, more of a decision's meaning is explicit for later reasoners and tools. The choice also has consequences for Alignment. A representation with sufficiently defined semantics may allow us to derive implementation artifacts and checks mechanically, rather than ask an engineer or agent to interpret its meaning each time. \autoref{4.2-governance-mechanisms:heading:semantic-commitment-and-mechanization} examines this opportunity.

A chronology disclaimer leads a transition about semantic meaning, after §1.1 and the opening of §3.2 have already established chronology. The recast retains a topic sentence and advances the new dimension.

**Meaning to preserve:** Meaning versus reconstruction; consequences for Alignment; existing cross-reference.

**Read in context:** Follows EARS paragraph144 (C38 now applied); precedes semantic-commitment table. No overlap with C38.

Word change: -9 (whitespace count; descriptive, not a target).

### S02 — Deferred optional proposal

Source: [book/latex/sources/part3/3.6-system-knowledge.tex:74](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part3/3.6-system-knowledge.tex:74)

**Current paragraph**

> These connections depend on more than finding records with matching names. The representations must identify the intended entities, preserve the distinctions needed for the analysis, and remain related as the system changes. The next question is how to maintain that correspondence.

**Proposed paragraph**

> We must also keep these relationships accurate as the system changes. The next section examines how engineers maintain that correspondence.

The end of Connecting Models repeats identity and adequacy cautions already demonstrated by entitlement and behavioral composition. The next section opens by repeating the same two conditions. Keep the transition but let it introduce maintenance.

**Meaning to preserve:** The prior examples retain identity-versus-meaning distinction, event semantics, refinement obligations; next opening retains specific correspondence conditions and DRY recommendation.

**Read in context:** Preceding paragraph explains stepwise refinement; following Maintaining Correspondence paragraph begins “A connection remains useful only while ...”. Keep both substantive paragraphs.

Word change: -21 (whitespace count; descriptive, not a target).

### S03 — Deferred optional proposal

Source: [book/latex/sources/part4/4.1-from-engineering-models-to-enforcement.tex:92](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part4/4.1-from-engineering-models-to-enforcement.tex:92)

**Current paragraph**

> Formal verification does not remove this problem. A proof assistant such as Lean can check that a formally stated proposition follows from its assumptions~\citep{lean-reference}. A model checker such as TLC can examine whether a model satisfies stated properties~\citep{lamport2002}. Neither establishes that the property we chose captures the engineering requirement. An agent can help formalize a requirement and develop a proof or check, but the engineer must still decide whether the formal property expresses what the system must do.

**Proposed paragraph**

> Formal verification evaluates precisely stated properties under explicit assumptions. A proof assistant such as Lean can check that a formally stated proposition follows from its assumptions~\citep{lean-reference}. A model checker such as TLC can examine whether a model satisfies stated properties~\citep{lamport2002}. Their results support an engineering claim when the formal properties and assumptions adequately express what the system must do. An agent can help formalize a requirement and develop a proof or check; the engineer must judge the adequacy of that interpretation.

The current paragraph repeats inadequacy three times: “does not remove”, “Neither establishes”, and “but ... still decide”. Reorganize it around the verification activities and the interpretive decision. This is a presentation option, not removal of a necessary qualification.

**Meaning to preserve:** Exact Lean/TLC capabilities and citations; correctness conditional on chosen properties/assumptions; agents can assist and engineer judges adequacy.

**Read in context:** Follows distinction between independent development/correlated errors and inadequate oracle. Next paragraph connects assurance cases and safety standards. The relation to originating requirements remains explicit.

Word change: +3 (whitespace count; descriptive, not a target).

### S04 — Deferred optional proposal

Source: [book/latex/sources/part4/4.2-governance-mechanisms.tex:298](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part4/4.2-governance-mechanisms.tex:298)

**Current paragraph**

> DocAble uses the failure model to guide fault-injection tests. The tests inject modeled failures at dependency boundaries while exercising the real service implementation, then inspect the result returned to the caller and the response of downstream consumers. They also exercise healthy operation, so a test cannot pass merely because every request fails. Where a failure affects admission, the test checks whether the required consequence follows. Reproducing existing behavior does not establish that the behavior is acceptable.

**Proposed paragraph**

> DocAble uses the failure model to guide fault-injection tests. The tests inject modeled failures at dependency boundaries while exercising the real service implementation, then inspect the result returned to the caller and the response of downstream consumers. They also exercise healthy operation, so a test cannot pass merely because every request fails. Where a failure affects admission, the test checks whether the required consequence follows.

A generic defensive ending follows concrete explanation that fault-injection tests use modeled required responses, exercise healthy operation and check admission consequences. It adds no new limitation or interpretation of the actual case.

**Meaning to preserve:** All actual test behavior, distinction among failures/responses, healthy-operation checks and admission consequences; E21 evidence comment.

**Read in context:** Earlier Testing Failure Responses paragraph explicitly says the failure model specifies what the receiving component must do. Next paragraph teaches failure provenance.

Word change: -11 (whitespace count; descriptive, not a target).

### S05 — Deferred optional proposal

Source: [book/latex/sources/part4/4.2-governance-mechanisms.tex:317](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part4/4.2-governance-mechanisms.tex:317)

**Current paragraph**

> Agentic implementation changes the economics of this work. Agents can help construct mutants, fault-injection harnesses, and regression tests, making systematic challenges to the checking machinery less expensive. The engineer still decides which faults matter and whether the experiments adequately represent them. A mutation score is not a reliability guarantee: it depends on the mutations selected, and some mutants preserve the program's behavior. Fault injection likewise covers only the failure conditions and responses exercised. Both techniques provide something more useful than a larger test count: evidence that selected violations can actually be detected.

**Proposed paragraph**

> Agentic implementation changes the economics of this work. Agents can help construct mutants, fault-injection harnesses, and regression tests, making systematic challenges to the checking machinery less expensive. The engineer chooses which faults matter and evaluates how adequately the experiments represent them. A mutation score depends on the mutations selected, including whether they change the program's behavior. Fault injection supplies evidence about the failure conditions and responses exercised. Both techniques provide something more useful than a larger test count: evidence that selected violations can actually be detected.

The paragraph has useful material, but three consecutive caution-shaped sentences postpone the closing benefit. Integrate the same interpretation conditions into an affirmative description of how to evaluate these techniques.

**Meaning to preserve:** Agentic cost reduction; human choice of fault classes; mutation-selection dependence and behavior-preserving mutants; scope of fault injection; memorable final contrast with a larger test count.

**Read in context:** After concrete validator-timeout and uniqueness-check incidents; before Choosing Mechanisms. Keep conclusion as synthesis, not a bare technical inventory.

Word change: -6 (whitespace count; descriptive, not a target).

### S06 — Deferred optional proposal

Source: [book/latex/sources/part4/4.2-governance-mechanisms.tex:491](/Users/davisjam/Projects/ada-tool/talks-and-notes/governance-catalog/book/latex/sources/part4/4.2-governance-mechanisms.tex:491)

**Current paragraph**

> Greater semantic commitment gives us more opportunities for mechanization, but we need not pursue all of them. A requirement may remain unrepresented, require expert judgment, be evaluated without enforcement, or be governed. Human review informed by adequate evidence may be more appropriate than mechanical enforcement of a poorly specified rule. \autoref{honest-gaps} shows these four possible stopping points.

**Proposed paragraph**

> How far should we mechanize the evaluation and enforcement of a requirement? A requirement may remain unrepresented, require expert judgment, be evaluated without enforcement, or be governed. Human review informed by adequate evidence may be more appropriate than mechanical enforcement of a poorly specified rule. \autoref{honest-gaps} shows these four possible stopping points.

This repeats the opportunity-is-not-a-command defense approved for removal in C08. A specific opening question gives the four stopping points their frame and retains rhetorical organization.

**Meaning to preserve:** Four dispositions, human review versus poorly specified mechanical rule, diagram reference, no claim that every stopping point is equally desirable.

**Read in context:** Follows legitimate overconstraint economics; next figure and definitions develop the possible dispositions.

Word change: -5 (whitespace count; descriptive, not a target).

## Latest approved C38/C39/C41 and closure

The latest packet supersedes my earlier preference for the shorter C39. Preserve both dimensions of limitation: what the model represents and what its checking machinery can observe. The approved paragraph uses the networking example and then makes that joint judgment explicit; it is longer for a useful teaching reason. C38 now says “natural language to express the required behavior,” avoiding an unnecessary substantive/non-substantive distinction. C41 now applies progressive determination from §1.3 to preservation of settled requirements and retains the investment criterion and Chapter5 transition. Root owns those approved changes.

The 130 thematic entries cover 121 distinct current-source sites across the eight requested propositions. They establish a source-indexed map of teaching, application, refinement, evidence, callback, and professional debate. Their counts describe this bounded semantic review, not an exhaustive census of every possible paraphrase. The broader candidate file is an unclassified discovery aid.

The latest direction is to stop rhetorical subtraction. Accordingly, the six S suggestions above remain in the design record only; none is needed for closure or should be applied without a later request. Close Review C after the fresh PDF shows the approved changes and passes acceptance review. The next substantial opportunity is conceptual reuse, as the user states.

## Protected rhetorical work

Preserve all user-listed sites C19, C22, C23, C31, C32, C33, C35, C37, C40 and C43. Their functions appear in the occurrence ledger where they match the eight themes. Also preserve §3.3's concluding contrast between its two structural models, §3.4's “Notice what this model omits” paragraph, §4.2's partial-generation topic, decoder opening/conclusion, and “Why observe a behavior when we could prevent it?” question. These passages teach transfer, frame decisions, or supply memorable synthesis.

Keep actual coverage limits, including service-flow runtime reconciliation, the sequential ownership-test driver, separate execution of TLC, evidence-file existence versus successful verification, and the discovery receipt gate. These are implemented-capability facts, not apologies about unfinished work. Keep the conditions attached to the set model and quantitative margins. Keep the personal explanation of the entitlement failure: authorial humility and engineering judgment are part of the evidence and voice.

Chapters1–2 and8 warrant professional positioning. Preserve the printer's safety debate, IBM delegation callback, “can we ship?” anecdote, revised model-based history and partial-generation acknowledgment, fixed-slice productivity concession, authority/competence argument, and institutional risk-acceptance distinction. The migration of software-medium history to1.7 gives8.2 a foundation to invoke; it does not make the later changed-economics debate redundant.

## Scope and method

Read both latest packets fully, the original tracked review and follow-up decisions, and the updated self-communicate textbook register. Read core §3.1–3.2 and §4.1 argument in context; followed the prose progression through §3.3–3.6 and relevant §4.2 subsections, plus Chapter1 foundations, Chapter2 opening/delegation/substrate discussions, summaries, and the mapped later/appendix passages. Figures, tables and formal conditions were checked where they bear on the proposed edits; this is not a claim of a fresh line-by-line audit of all 57,235 whitespace words in Chapters1–4.

The occurrence ledger counts semantically reviewed paragraph/caption sites, not raw negative words. Themes overlap; counts are not a cut target and not an exhaustive frequency estimate of every paraphrase in the book. The unclassified candidate search file preserves broader discovery for further review. Canonical LaTeX only; unpublished field-guide sources excluded. No manuscript/build/git mutation performed.
