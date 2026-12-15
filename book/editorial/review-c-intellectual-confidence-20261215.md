# Review C — Intellectual confidence and respect for the reader

Review date: 15 December 2026. **Status: C01–C18 and the two explicit mixed-case recasts landed after author approval; C16 and C17 use the revised copy below. Supplemental proposals remain separate and unlanded.** This review uses the current sources after the approved example consolidation. It considers the relevant passages and their surroundings across Chapters 1–8 and the published Appendices A–C; it is not a claim to have classified every sentence. Retained but unpublished field-guide sources are excluded.

The governing distinction is functional. A negative construction can state a theorem's assumptions, teach a distinction, or rehearse an unnecessary defense. Searching for “does not,” “need not,” or “not necessarily” finds candidates, not defects.

## Recommendation

Preserve technical qualifications generously, preserve deliberate teaching, and cut repeated general disclaimers selectively. The clearest problem is a cumulative habit of adding a defensive last sentence after the substantive explanation is complete. The book often explains the relevant limit precisely and then adds a less useful summary such as “not a guarantee.” Removing that second sentence can strengthen the explanation without weakening its accuracy.

I would use “underestimates the reader” for the third category. The manuscript rarely insults its audience overtly. Some sentences nevertheless ask an intelligent reader to dismiss an unreasonable interpretation, or repeat a distinction immediately after teaching it. Their cumulative effect can be patronizing.

| Category | What the passage contributes | Default action |
|---|---|---|
| A — Necessary qualification | A truth condition, evidence boundary, failure mode, or distinction that changes an engineering decision | Preserve |
| B — Useful teaching | An explanation or counterexample that helps a novice make a distinction or transfer it to a new problem | Preserve at the teaching site; use a short callback when it returns |
| C — Unnecessary defense | An imagined unreasonable inference, a generic limitation after specific limits, or repetition with no new teaching function | Cut, consolidate, or state the substantive claim affirmatively |

A passage can contain all three. Classify clauses and sentences in context; do not assign a whole paragraph to C because its ending is weak.

## A — Preserve these qualifications

These are particularly useful calibration examples. Their grammar resembles the proposed cuts, but deleting them would change the book's meaning.

| Site | Passage or distinction | Why it belongs |
|---|---|---|
| §1.1 — engineering judgment | A successful outcome does not justify having omitted a required check. | Separates the quality of a decision from luck in its outcome. This is both a substantive professional claim and important undergraduate teaching. |
| §2.4 — composed reliability | “The independence assumption is deliberately simple; real implementation failures may be correlated, and a product's features are not necessarily equally difficult.” | The calculation illustrates a relationship under assumptions; it is not an empirical estimate of agent performance. |
| §3.4 — safety and liveness | “A job can obey every ordering rule and still never finish.” | A concrete counterexample establishes why correct ordering and eventual completion are different properties. |
| §3.5 — service-flow policy | The declared policy, deployment correspondence, and runtime traffic are different subjects of evaluation. | Removing the actual absence of runtime reconciliation would attribute machinery and evidence to DocAble that it does not possess. |
| §4.3 — discovery gate | The gate does not establish that extracted requirements were complete, read, or followed. | Its implemented condition is narrower than compliance. This is the mechanism's contract, not apologetic prose. |
| §4.5 — control interactions | Finite-context competition and incompatible read-only requirements escape a simple read/write conflict model. | These are engineering discoveries that motivate a richer model. |
| §5.2 — memory | Managed graph memory is not the process's total resident memory. | Otherwise the reader could substitute a small internal allocation for the operational quantity that determines provisioning. |
| §6.2 — verification machinery | The lint checks evidence declarations but does not execute the evidence. | Existence of a verification artifact and successful verification are different claims. |
| §7.2 — independence | Independence from the producer's willingness to comply does not imply statistical independence of errors. | Prevents an invalid probabilistic inference from an enforcement arrangement. |
| Appendix A — extraction | Extraction failure can produce an empty contribution. | An empty result cannot be treated as evidence that no requirement applies. |

Preserve assumptions, domains, denominators, current-versus-proposed machinery, and distinctions between observed evidence and inferred conclusions. “Unfinished” work is not incidental when removing it would imply that a check runs, that an artifact is fresh, or that a system property has been established.

The Author's Note should also retain its personal acknowledgment of compromises and mistakes. It establishes the character of an account of engineering practice. Review C should not remove human humility simply because it resembles a qualification grammatically.

## B — Helpful to an undergraduate

| Site | Teaching to preserve | What the novice gains |
|---|---|---|
| §1.1 — activities and processes | Recurring activities are not mandatory chronological phases. | A way to read the vertically organized diagram without mistaking it for a process prescription. This remains the main teaching site. |
| §1.1 — chronology and explicitness | Iterative work can use formal models; plan-driven work can depend on informal judgment. | Two independent dimensions replace a misleading opposition between methodological camps. |
| §1.3 — progressive determination | New evidence can reopen choices after earlier commitments narrowed them. | The nested-region figure does not become a claim of irreversible or monotonic development. Preserve the idea; its wording can be more direct. |
| §1.5 — component and system evidence | A component test does not establish a property that depends on interactions among components. | Explains why scope matters, and why increased test fidelity can make diagnosis harder. |
| §3.1 — unspecified choices | Unknown, tacit, and genuinely free choices are distinct. | Students should not infer that silence delegates unlimited discretion. |
| §3.6 — several models | Different questions warrant different purposeful representations. | A reason to avoid demanding one comprehensive model, rather than a generic warning against overengineering. |
| §4.2 — partial generation | Generate what the model determines and use human or agent judgment for the remainder. | A constructive engineering option. It does not merely repeat that a model can omit details. |
| §4.2 — semantics and freedom | Precise meanings can coexist with substantial implementation freedom. | Separates precision of the requirement from the number of acceptable realizations. |
| §4.3 — client and server checks | Early feedback and authoritative enforcement serve different purposes. | Prevents a novice from treating the repeated check as needless duplication. |
| §5.3 — descriptive recovery lesson | “We can model existing designs to understand their differences without committing to eliminate those differences.” | An explicit lesson generalizes a real episode. Its relationship to active alignment is a useful closing connection. |
| §5.4 — partial mechanization lesson | A procedure can be triggered mechanically while its substantive decisions remain delegated. | The lesson names the reusable idea illustrated by the episode. Its repetition of Chapter 4 is productive application. |
| Appendix C — syllabus | “This is a sequence of instruction, not a prescribed sequence of engineering activities.” | A syllabus is actually chronological. The local risk of misreading is real, even after Chapter 1 teaches the general distinction. |

I would **retain the Chapter 5 lessons**, including the generalization about partial mechanization. The author deliberately uses italicized lessons to help students extract transferable ideas from episodes. Repeating a principle at the end of a worked example is not, by itself, defensive exposition.

I would also retain §5.2's callback from metric to measurement, followed by its discussion of workload and configuration. A reader should not need perfect recall of Chapter 1. Likewise, Appendix B's distinction between independently checked correspondence and intended design remains useful immediately after the advice to rely on independent checks. A practical appendix must support consultation out of sequence.

## C — Clear candidates for deletion or tightening

The following records the approved changes. C01–C18 are landed, with revised C16 and C17 copy. Source locations describe the reviewed revision; removed text is archived in the cutting room floor. Citation keys, labels, evidence annotations, and wrappers are preserved.

### C01. Frontmatter — commodity intelligence

Source: [frontmatter/0.4-the-books-language.tex:64](../latex/sources/frontmatter/0.4-the-books-language.tex#L64)

> The term describes an economic change, not a claim that such intelligence is free, unlimited, excellent, or sufficient for engineering.

**Proposal:** Delete the sentence.

The preceding definition already identifies the economic relationship. The inventory of unreasonable interpretations makes the reader defend their understanding of an ordinary qualified claim.

### C02. §1.2 — consequentiality

Source: [part1/1.2-requirements.tex:83](../latex/sources/part1/1.2-requirements.tex#L83)

> Calling a choice consequential does not establish that every mistake involving it would be catastrophic.

**Proposal:** Delete the sentence.

The paragraph has just distinguished consequentiality, criticality, and severity. That explanation teaches; this extra reassurance anticipates an inference the explanation gives the reader no reason to make.

### C03. §1.6 — traceability caption

Source: [part1/1.6-traceability.tex:26](../latex/sources/part1/1.6-traceability.tex#L26)

> Arrows are read in their labeled direction; the dashed relationship warrants investigation rather than establishing a product defect.

**Proposal:** The dashed relationship warrants investigation rather than establishing a product defect.

Reading labeled arrows in their direction needs no instruction here. The dashed edge has a special evidentiary meaning and does need explanation. Edit within the sentence rather than deleting the entire qualification.

### C04. §3.1 — delegation and degrees of freedom

Source: [part3/3.1-context-is-the-first-modeling-problem.tex:104](../latex/sources/part3/3.1-context-is-the-first-modeling-problem.tex#L104)

> Ultimately, the engineer still determines which results are acceptable and which requirements the chosen implementation must satisfy.

**Proposal:** Delete the sentence.

The paragraph develops an affirmative opportunity: delegate investigations rather than prematurely choose an algorithm. This generic responsibility reminder interrupts its conclusion. The book already establishes responsibility; the next subsection supplies the concrete requirements-versus-scaffolding distinction.

### C05. §3.2 — multiple routes caption

Source: [part3/3.2-constructing-and-using-engineering-models.tex:28](../latex/sources/part3/3.2-constructing-and-using-engineering-models.tex#L28)

> The arrows describe sources and uses, not a prescribed chronological sequence.

**Proposal:** Delete the sentence.

The caption already describes several origins, three uses, and further discoveries. The section develops nonchronological work concretely. This repeats the general defense after the substantive account has done the work.

### C06. §4.2 — functions of governance caption

Source: [part4/4.2-governance-mechanisms.tex:70](../latex/sources/part4/4.2-governance-mechanisms.tex#L70)

> These functions may be combined in one mechanism; each governs only the requirements and evidence within its scope.

**Proposal:** These functions may be combined in one mechanism.

Combining functions is a useful conceptual distinction. The second clause names no limit or failure mode beyond the word scope.

### C07. §4.2 — governance around a change caption

Source: [part4/4.2-governance-mechanisms.tex:133](../latex/sources/part4/4.2-governance-mechanisms.tex#L133)

> Each mechanism provides assurance only within its scope.

**Proposal:** Delete the sentence.

The caption already says which mechanism restricts operations, records interactions, and evaluates evidence. The surrounding prose gives the actual limits. This general sentence contributes less than those concrete statements.

### C08. §4.2 — mechanization caption

Source: [part4/4.2-governance-mechanisms.tex:207](../latex/sources/part4/4.2-governance-mechanisms.tex#L207)

> Greater semantic commitment creates more opportunities for mechanization, but does not require us to pursue them.

**Proposal:** Greater semantic commitment creates more opportunities for mechanization.

An opportunity is not a command. Retain the surrounding discussion of partial generation and degrees of freedom; those teach distinct engineering choices.

### C09. §4.2 — margin caption

Source: [part4/4.2-governance-mechanisms.tex:419](../latex/sources/part4/4.2-governance-mechanisms.tex#L419)

> Measured margin is evidence about available freedom, not a guarantee.

**Proposal:** Delete the sentence.

The caption consistently calls the numbers measurements. The following prose explains re-evaluation and the workload under which the measurements hold. Keep those specific conditions.

### C10. §4.2 — margin discussion

Source: [part4/4.2-governance-mechanisms.tex:423](../latex/sources/part4/4.2-governance-mechanisms.tex#L423)

> The margin does not prescribe which implementation to choose, nor does it guarantee that a proposed change will remain acceptable.

**Landed:** Delete the sentence; retain the following re-evaluation instruction, changing its subject from “It” to “Measured margin” so the antecedent remains explicit.

The surrounding sentences explain exploration near and far from the bound. Re-evaluation is actionable; this repeated non-guarantee adds no condition.

### C11. §4.2 — enforcement dispositions caption

Source: [part4/4.2-governance-mechanisms.tex:496](../latex/sources/part4/4.2-governance-mechanisms.tex#L496)

> These are possible dispositions, not equally desirable outcomes.

**Proposal:** Delete the sentence.

Listing possible states does not imply that they are equally desirable. The chapter explains why an engineer might choose different treatments for different requirements.

### C12. C: table disclaimer — part6

Source: [part6/6.1-software-factory.tex:102](../latex/sources/part6/6.1-software-factory.tex#L102)

> The examples identify decisions and questions for engineering DocAble and its factory; they do not constitute a complete specification of either system.

**Proposal:** The examples identify decisions and questions for engineering DocAble and its factory.

The caption identifies examples, and the table presents questions/decisions. No reasonable inference of a complete specification needs rebuttal.

### C13. C: table disclaimer — part6

Source: [part6/6.2-inside-docables-software-factory.tex:65](../latex/sources/part6/6.2-inside-docables-software-factory.tex#L65)

> R1--R8 summarize the requirements introduced by kind in \magevalue{sec:mage-by-example}; they are not a complete specification of the product or its factory.

**Proposal:** R1--R8 summarize the requirements introduced by kind in \magevalue{sec:mage-by-example}.

The caption already identifies principal requirements and this sentence calls them a summary. Retain the cross-reference; preserve the later numerical registry-population and lint-coverage limitations.

### C14. C: local duplicate of A material — part6

Source: [part6/6.3-evaluating-docable.tex:95](../latex/sources/part6/6.3-evaluating-docable.tex#L95)

> The reported comparisons do not establish those broader claims.

**Proposal:** Delete this sentence only.

At the end of line 95, this repeats the prior three sentences explaining exactly why transcript comparisons and a human reference do not establish reader fitness. Delete only this final sentence; preserve the actual limitation and required reader/task/environment evidence.

### C15. C: generic completeness disclaimer; optional low priority — part7

Source: [part7/7.2-what-the-theory-predicts.tex:106](../latex/sources/part7/7.2-what-the-theory-predicts.tex#L106)

> The cells describe their primary contributions, not an exhaustive account.

**Proposal:** Delete this sentence only.

The table compares Modeling/Alignment contributions and makes no completeness claim. A conservative single-sentence cut leaves all propositions, hypotheses, causal conditions and soundness limits unchanged.

### C16. A substance in defensive form — part8

Source: [part8/8.4-the-engineer.tex:218](../latex/sources/part8/8.4-the-engineer.tex#L218)

> This book is not an education study, so the argument that follows is a professional hypothesis rather than a curricular finding.

**Landed replacement:** Based on my experience engineering with agents and teaching software engineering, I offer the following recommendations for engineering education.

Preserve the epistemic status of the educational recommendations while removing an apology about what kind of book this is. The published teaching appendix contains actual course experience; this section offers broader proposals.

### C17. C: unnecessary job-title inference — part8

Source: [part8/8.4-the-engineer.tex:268](../latex/sources/part8/8.4-the-engineer.tex#L268)

> This does not make every software engineer a project manager. It makes decomposition, dependency management, sequencing, and integration part of the technical problem of converting abundant implementation capacity into coherent engineering progress.

**Landed replacement:** These are technical responsibilities, not merely project-management responsibilities. Decomposition, dependency management, sequencing, and integration determine whether abundant implementation capacity yields coherent engineering progress.

The paragraph advocates coordination competencies. Nothing has claimed a universal change of job title. Keep the concrete implication rather than defending against that inference.

### C18. C: unnecessary literal reading — appendix-practicing-mage

Source: [appendix-practicing-mage/brownfield-migration.tex:16](../latex/sources/appendix-practicing-mage/brownfield-migration.tex#L16)

> They are not dates in a rollout plan.

**Proposal:** Delete this sentence only.

The preceding sentence says these are exit criteria; the following sentence explains that different surfaces can return to reconciliation. Those are useful operational instructions. Dates have not been suggested.

## Mixed cases: preserve the idea, reconsider its presentation

**Progressive determination, §1.3.** Preserve both the idealized figure and the possibility of reopening decisions. Replace the defensive explanation of what the figure is not claiming with the behavior it represents:

> The figure presents progressive determination as nested regions. As engineers make consistent commitments, the space of acceptable realizations narrows. New evidence can lead engineers to revise earlier commitments and reopen that space.

Replace “The figure” with the existing figure cross-reference during implementation. Retain the surrounding discussion of multiple acceptable implementations. This is an affirmative recasting of a necessary qualification, not a deletion of it.

**“Models Are Not a Silver Bullet,” §3.1.** The title makes rebuttal the organizing purpose of a section that actually teaches how models can fail. “Evaluating Engineering Models” would better identify the student's task. Preserve the concrete risks: wrong scope, mistaken authority, omitted distinctions, incorrect assumptions, and internally correct analysis of an inadequate model. Preserve Brooks's citation and intellectual connection; a literary allusion is not itself an offense against confidence. There is no need to remove all negative sentences from this passage.

**Responsibility reminders.** The generic ending in C04 is dispensable, but the formal-methods discussion's account of who chooses properties, assumptions, and the implementation relationship is useful. Likewise, choosing fault classes in mutation testing is substantive engineering work. Replace generic responsibility reminders with those decisions where the decisions are not yet explained; do not delete concrete descriptions merely because they name the engineer.

**Captions.** A figure can be consulted separately, so a specific qualification can belong in both caption and prose. For example, illustrative numerical values must remain labeled as illustrative when the surrounding chapter recounts measured DocAble results. A measurement envelope also matters in a caption claiming a quantitative result. By contrast, generic “within scope” and “not a guarantee” endings rarely help a standalone reader understand what the scope actually is.

## Chapter 8: preserve and develop the debate

Chapter 8 has earned its argumentative purpose through the methodology, case material, and theory. It should engage reasonable competing positions, make concessions where necessary, and explain why the author reaches a different conclusion. Do not apply a global rule against rebuttals or “not X” constructions here.

Preserve particularly:

- **The fixed-slice productivity argument in §8.1.** Retain the conditional concession that the argument holds if coding alone accelerates and everything else remains unchanged. It makes the disagreement precise: implementation costs can affect the surrounding engineering process.
- **Agile, code as design, and model-based traditions in §8.2.** The costs of maintaining correspondence and the changed economics of modeling machinery are the substance of the comparison. This is the proper home for examining MAGE's relationship to those traditions.
- **Physical-engineering transfer in §8.3.** A maintained digital twin does not supply authorization, change realization, or post-change evidence by itself. Those missing functions make the argument about governed change useful.
- **The conception of an engineer in §8.4.** “The answer is decidedly not whatever tasks machines happen to perform poorly today” is a thesis, not an apology. Retain the discussion of durable knowledge, authority, competence, entry-level experience, and the pleasure of programming.
- **Risk acceptance and evidence.** “A decision to accept an inadequately bounded risk does not make the risk bounded” distinguishes institutional authority from an engineering conclusion.
- **The yard-bridge anecdote and professional traditions.** Their human voice and argument should survive consolidation.

The author revised C16 to state the experiential basis of the educational recommendations and C17 to preserve the substantive distinction between technical and administrative coordination. Both are landed in that form.

The rhetorical division is: **teach the methodology in Chapters 3–4; demonstrate it in Chapters 5–6; explain it in Chapter 7; debate its implications in Chapter 8.** Chapter 1 teaches disciplinary distinctions; Chapter 2 challenges assumptions and establishes the opportunity. These purposes guide judgment, not a rigid prohibition on argument elsewhere.

## Rules for the systematic pass

1. **Name the sentence's function before editing.** Does it establish a condition, distinguish two claims, correct a plausible novice inference, summarize a lesson, make a transition, or answer a substantive counterargument? A sentence without a new fact can still do necessary rhetorical work.
2. **Apply the deletion test.** If removing it makes the preceding claim false, stronger than the evidence, or operationally misleading, preserve the substance. Check numbers, domains, implementation status, and quantifiers.
3. **Apply the novice test.** Identify the precise inference a competent undergraduate could reasonably make at this point, and what the passage teaches them instead. “The reader might misunderstand” without naming the misunderstanding is insufficient justification.
4. **Look backward locally before looking book-wide.** A qualification repeated twice in one paragraph is a better candidate than a brief callback several chapters later. The book's reader is intelligent, not equipped with perfect recall.
5. **Protect productive repetition.** Topic sentences, verbal explanations of equations, explicit lessons, summaries, independent captions, and consulting appendices have legitimate reasons to revisit an idea.
6. **Prefer a concrete boundary to a general reassurance.** State that a gate checks artifact existence, that a measurement excludes mapped memory, or that a graph omits runtime observations. After that, a second “not a guarantee” usually adds nothing.
7. **Distinguish available choices from required choices.** An opportunity for mechanization does not need a disclaimer that it is optional. A real economic tradeoff or a reason to leave judgment delegated does deserve explanation.
8. **Preserve the author's confidence and humanity together.** First-person judgment, humor, acknowledgment of a real mistake, and a limited-time engineering decision are not apologies. Do not replace the experienced engineer with an impersonal narrator.
9. **Give Chapter 8 its argumentative license.** Test whether a counterargument changes the position being defended. Preserve serious disagreements and warranted concessions; cut only generic self-protection or imaginary implications.
10. **Check cumulative tone after the local decisions.** Read the revised section continuously. It should develop its subject rather than end every paragraph by denying a stronger claim. Do not impose a quota for negative constructions or caveats.

For an implementation pass, record: source; exact sentence; the nearby claim; A/B/C classification; the plausible inference or decision at stake; earlier teaching site; proposed disposition; and the meaning that must survive. Archive substantive removals in the cutting room floor before editing. Check figure/caption/body agreement, then build and inspect the affected pages. Changes affecting empirical claims should receive a second evidence check.

No numerical cut target is appropriate. This review recommends eighteen narrow changes and several possible recastings, while explicitly preserving substantially more technical and pedagogical qualifications. The objective is prose that trusts the reader and accurately represents the engineering.

## Additional protected-site register

The following later-chapter sites were checked as calibration cases. They should not be swept up by searches for negative wording or incomplete implementation status.

- [part5/5.2-one-problem-many-models.tex:41](../latex/sources/part5/5.2-one-problem-many-models.tex#L41): “A satisfactory design need not be replaced merely because a better one exists. Engineering time is limited, and other problems may deserve it more.” Preserve. The author accepted chunking until a real document broke the design. The contrast teaches prioritization and protects authentic limited-resource judgment.
- [part5/5.2-one-problem-many-models.tex:86](../latex/sources/part5/5.2-one-problem-many-models.tex#L86): “The bound depends on bounded streaming buffers, a structural skeleton whose size remains inside the declared envelope, and bounded active state at each media consumer.” Preserve this and the remainder of the paragraph, including streaming the write path and oversized/pathological cases. The claimed memory bound would be false without these conditions.
- [part5/5.2-one-problem-many-models.tex:231](../latex/sources/part5/5.2-one-problem-many-models.tex#L231): “That was not the process's total resident memory: the library used memory mapping, and resident mapped pages and other allocations required separate accounting.” Preserve. One MiB of managed graph cannot substitute for total resident memory; deleting this would change the empirical conclusion.
- [part5/5.2-one-problem-many-models.tex:216](../latex/sources/part5/5.2-one-problem-many-models.tex#L216): “The numerical values are illustrative.” Preserve. The prediction-residual diagram appears inside an actual DocAble episode; otherwise a reader may treat its values as historical measurements.
- [part5/5.4-engineering-the-environment.tex:19](../latex/sources/part5/5.4-engineering-the-environment.tex#L19): “It did not resolve the conflict; that work remained.” Preserve. This states the semantics of git cherry-pick --quit and what recovery must do next. Removing it can make the recovery action appear to finish the repair.
- [part5/5.4-engineering-the-environment.tex:57](../latex/sources/part5/5.4-engineering-the-environment.tex#L57): “Separating these schedules reduces repeated computation and blocking latency, but delays detection of failures that escape the per-merge checks.” Preserve. The new check schedule buys throughput by accepting detection delay; this changes the operating decision.
- [part6/6.2-inside-docables-software-factory.tex:303](../latex/sources/part6/6.2-inside-docables-software-factory.tex#L303): “This is a structural admission condition: the lint does not execute the declared evidence, and verifier and enforcer names are checked only for nonemptiness.” Preserve alongside the family/module granularity and fingerprint exceptions. This describes materially weaker machinery than a reader might infer from a complete registry row.
- [part6/6.2-inside-docables-software-factory.tex:309](../latex/sources/part6/6.2-inside-docables-software-factory.tex#L309): “Standing reverse-coverage checks and broader requirements-query integration remain proposed extensions.” Do not delete as merely unfinished-work status: it separates a one-off review from standing machinery. If recast later, preserve that distinction, e.g. “The reverse-coverage review was a one-off investigation; the implemented arrangement did not include standing reverse-coverage checks or broader requirements-query integration.” No need to add that longer replacement now.
- [part6/6.3-evaluating-docable.tex:91](../latex/sources/part6/6.3-evaluating-docable.tex#L91): “Agreement between scoring passes measures repeatability rather than agreement with accessibility experts.” Preserve the footnote. Repeated model judging does not provide expert agreement.
- [part6/6.3-evaluating-docable.tex:109](../latex/sources/part6/6.3-evaluating-docable.tex#L109): “Student labor figures are corpus-level averages. Individual document timings and subsequent review effort were not measured.” Preserve. These limitations prevent inference of matched-document labor savings or total end-to-end production cost from inference expenditure.
- [part7/7.1-toward-a-theory-of-mage.tex:54](../latex/sources/part7/7.1-toward-a-theory-of-mage.tex#L54): “An agent need not get everything right on its first attempt.” Preserve. Realization includes checking/correction; this distinguishes the episode-level event from per-attempt success, so the probability decomposition is interpreted correctly.
- [part7/7.2-what-the-theory-predicts.tex:138](../latex/sources/part7/7.2-what-the-theory-predicts.tex#L138): “Independence here concerns the mechanism's ability to act without relying on the producer to obey; it does not mean that every source of error is statistically independent.” Preserve. This avoids importing the wrong probability assumption into an enforcement argument.
- [part7/7.2-what-the-theory-predicts.tex:252](../latex/sources/part7/7.2-what-the-theory-predicts.tex#L252): “They do not yet supply a validated universal score.” Preserve in the GEE-quality discussion. Independent characterization is required to avoid circular tests of the theory; the next sentence explains why counting checks fails.
- [part7/7.4-research-agenda.tex:203](../latex/sources/part7/7.4-research-agenda.tex#L203): “Expected delivery alone permits substantial variation in outcomes.” Preserve this paragraph: it motivates chance constraints and task-class requirements because aggregate expected delivery can hide unacceptable failures or easy-task selection.
- [part8/8.1-reorganization-of-se.tex:37](../latex/sources/part8/8.1-reorganization-of-se.tex#L37): “If assistance accelerates only code writing while the surrounding work stays unchanged, the fixed-slice argument largely holds.” Preserve with the countercase and evidence. This is the author engaging a substantive competing productivity argument, not placating a hostile reader.
- [part8/8.2-software-rejoins-engineering.tex:80](../latex/sources/part8/8.2-software-rejoins-engineering.tex#L80): “These implementation-centered starting points can support model-last work, although the accounts do not establish that models followed implementation or describe a uniform methodology for constructing and maintaining them.” Preserve. A code-centered starting point does not establish a documented chronological methodology. Deleting this silently upgrades inference into observed practice.
- [part8/8.3-agentic-engineering-beyond-software.tex:50](../latex/sources/part8/8.3-agentic-engineering-beyond-software.tex#L50): “A maintained twin does not by itself supply the rest of a governed change process.” Preserve with the proposed-change representation, realization, authorization and post-change evidence requirements. A faithful current-state representation cannot guarantee safety of a modified physical system.
- [part8/8.4-the-engineer.tex:115](../latex/sources/part8/8.4-the-engineer.tex#L115): “A decision to accept an inadequately bounded risk does not make the risk bounded.” Preserve with the institutional argument. This distinguishes who may authorize proceeding from what engineering evidence establishes; it is not generic human-responsibility boilerplate.
- [part8/8.4-the-engineer.tex:171](../latex/sources/part8/8.4-the-engineer.tex#L171): “These are reports of experience, not measurements of output.” Preserve along with the matched-cohort statistical qualification. Self-report productivity and measured output are not interchangeable.
- [part8/8.4-the-engineer.tex:21](../latex/sources/part8/8.4-the-engineer.tex#L21): “The answer is decidedly not whatever tasks machines happen to perform poorly today.” Preserve. This opening stakes out a conception of the profession and motivates the authority/competence argument. It is not defensive qualification.
- [appendix-handbook/model-driven-deployment.tex:115](../latex/sources/appendix-handbook/model-driven-deployment.tex#L115): “Its generated allowlists for document-format access illustrate the remaining risk: the C# checks consume the generated JSON, but the inspected arrangement has no equivalent regeneration-and-comparison gate for that file.” Preserve. This is an implemented coverage limitation with a specific operational consequence: the checker can correctly enforce a stale allowance. It is not a development-status aside.
- [appendix-handbook/governed-delegation.tex:92](../latex/sources/appendix-handbook/governed-delegation.tex#L92): “DocAble's aggregator catches extraction exceptions and allows the failed adapter to contribute no records; its tests exercise this degraded-empty behavior.” Preserve with no-match/budget-exclusion/extraction-failure distinctions. An empty result cannot be treated as evidence that no requirement applies.
- [appendix-handbook/job-ownership-and-recovery.tex:25](../latex/sources/appendix-handbook/job-ownership-and-recovery.tex#L25): “A valid lease does not authorize every effect. A successful effect claim does not establish that the operation finishes. An artifact may exist without a terminal database record.” Preserve all three. They identify distinct failure states and recovery actions, not three stylistic repetitions of one caveat.
- [appendix-teaching-mage/organizing-a-course.tex:25](../latex/sources/appendix-teaching-mage/organizing-a-course.tex#L25): “This is a sequence of instruction, not a prescribed sequence of engineering activities.” Preserve despite the chronology motif elsewhere: a syllabus table is an actual ordered schedule, and the next sentence explains the concurrent project and revisiting of decisions. A reader can reasonably mistake course organization for a prescribed development process here.
- [appendix-teaching-mage/regulation-grounded-projects.tex:24](../latex/sources/appendix-teaching-mage/regulation-grounded-projects.tex#L24): “It need not attempt comprehensive legal compliance.” Preserve. A regulation-grounded semester project can otherwise invite unsupported whole-regulation claims; the next concrete course example prohibits precisely such claims.
- [appendix-teaching-mage/assessing-competence.tex:8](../latex/sources/appendix-teaching-mage/assessing-competence.tex#L8): “During the 2026 offering, I observed that students could complete project activities with the assistance of coding agents without necessarily acquiring the knowledge those activities were intended to teach.” Preserve. This motivates incremental individual assessment and should not become a hypothetical prediction or a generic accountability reminder.
