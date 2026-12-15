# audit.md — a playbook for auditing prose

This is an **agent-facing** style doc — a resource of the `self-communicate` skill, not a catalogue entry.
It is not rendered to HTML or served; it is read by an agent authoring or auditing prose.

## What this is

A procedure an LLM runs over a passage of prose to grade it and emit concrete fixes. It operationalizes
the three style sources into a checklist:

- [`rhetoric.md`](rhetoric.md) — the rhetoric toolkit and the sameness/density tells.
- [`voice.md`](voice.md) — the target voice (Prof. Davis) with verbatim exemplars.
- [`document-types.md`](document-types.md) — the document-type taxonomy (book / tutorial / reference /
  design doc / blog), each with type-specialized checks the passes below do not carry.
- The house-rules writing-style discipline — active voice, say-it-once, cut-qualifiers, describe-don't-sell,
  and the interpretability principle (a passage must stand alone; describe artifacts by role, not by
  unshipped filename).

**Name the document type first.** Before Pass 1, consult [`document-types.md`](document-types.md) and name
the type (engineering book, tutorial, reference/API doc, design doc, blog/keynote). The type carries
**artifact-scale checks** the per-passage passes below miss — a thesis that must recur across a book's
chapters, a visual per chapter, a section-length cap, a tutorial that must not smuggle a thesis. Add the
type's specialized rules (see that file's §"How the audit uses this file") to the findings, then run the
passes.

Run the passes **in order**. Each pass says what to DETECT (a heuristic mechanical enough to actually
apply) and the FIX. Collect findings as you go; rank and format them at the end.

---

## Pass 1 — Rhythm across the passage

Read the section linearly before using searches to locate possible patterns. Inspect its cumulative
rhythm across neighboring paragraphs and adjacent sections, following
[`voice.md`](voice.md#straight-line-engineering-prose). Counts can locate a passage to read; they cannot
establish a defect or a target reduction. The primary problem is repeated rhetorical choreography,
including constructions with different words. Preserve repetition that establishes correspondence,
teaches a distinction, or gives the author a memorable line.

For each candidate, read the surrounding two paragraphs with the replacement in place. Verify that
the affirmative claim is prominent, discarded contrasts are redundant, and no essential condition,
evidence boundary, citation, or technical term has changed. Prefer fewer demonstrable improvements.

- **Em-dash density.** Count em-dashes (`—`) per 100 words, and flag any single sentence with two or more.
  **Detect:** more than ~1 dash per 40–50 words, or a passage that uses the dash for *every* aside,
  insertion, and pivot — the "universal joint" pattern. **Fix:** vary the punctuation *and the structure* —
  a period (two sentences), a comma (a light aside), a semicolon (two linked clauses), or a **bullet /
  numbered list** where you are really enumerating; a colon only for a genuine setup→payoff. Do **not**
  reflexively swap every dash for a colon — that just trades one tell for another. Plain declarative
  sentences and lists are first-class in this register; a doc need not be all flowing prose. Keep the dash
  only where it improves the passage. Do not set a target reduction.
- **A single figure on a fixed beat.** **Detect:** the same rhetorical figure recurring paragraph after
  paragraph — most often the **mechanical tricolon** (three-item parallel lists on repeat) or the
  **reflexive correction** (“not merely,” “rather than,” “the point is not,” or a rejection followed by
  “instead” can repeat the same move). Also watch for colon-led reveals and semicolon chains on every
  beat. **Fix:** state the engineering claim directly where the rejected alternative adds no useful
  boundary. Retain contrasts and parallel structures that earn their place. Change the reasoning's
  presentation rather than merely exchanging punctuation or substituting another rhetorical figure.
- **Uniform sentence length / cadence.** **Detect:** a run of sentences all roughly the same length
  (say, 5+ sentences all 15–25 words with the same subject-verb-object shape). Machine prose drones at one
  tempo. **Fix:** break the beat. Put a short 3–6-word sentence next to a long one. Front-load a
  fragment. The house voice alternates aphoristic declaratives with longer explanatory chains — mirror
  that rhythm (see `voice.md`).
- **Ornament burying the argument.** **Detect:** a paragraph so dense with figures that the point is hard
  to extract on one read. **Fix:** state the point plainly first, then add back *one* figure where it
  sharpens the sentence.
- **Synonym churn on a technical term.** **Detect:** one defined thing called three names across a
  passage — *mechanism* / *control* / *apparatus* / *machinery* used interchangeably; *gate* and *check*
  and *guard* for the same artifact. Elegant variation is a prose virtue and a technical-writing defect:
  a reader who meets a second word assumes a second thing. **Fix:** fix the term and repeat it. Reach for
  a synonym only where the referent genuinely widens, and where the vocabulary is *settled* (see
  `lexicon.md`) the settled word wins. Repetition of a defined term is not a style problem.

**Mechanical joins (book prose only).** Two greps, both cheap, both catching a class a careful read
misses because the defect is in the *agreement between* two places:

- **Point-directive drift.** Every `<!-- point: <slug> | <summary> -->` asserts a claim the prose beneath
  it is supposed to make. An edit that rewrites the prose and leaves the summary alone silently moves
  them apart. **Detect:** for each directive in the file, read its summary against the paragraph that
  follows and confirm the claim is still there. **Fix:** rewrite the summary. **Keep the slug** — it is a
  join key the derived models index on; retiring it is a separate, declared change.
- **Numeral aliases.** A figure reconciled in digits can survive in words three paragraphs later. A
  digit-grep cannot see "about thirty-two thousand". **Detect:** for every number the pass touches, grep
  its spelled-out form too — in prose, point summaries, and captions. **Fix:** update every form, or
  state why one deliberately differs.

## Pass 2 — Voice match (vs `voice.md`)

Compare against the target voice. The exemplars in [`voice.md`](voice.md) are the reference.

**Match the register to the reader's purpose.** Use [`textbook.md`](textbook.md) for a book's mainline
and sustained explanations: check whether the prose develops the reasoning needed to understand and
apply the idea. Use the documentation exemplars for reference entries and procedures. A reference
that keeps persuading has drifted, and so has a textbook passage compressed until the reader must
supply its reasoning. First person, direct address, and questions are compatible with textbook prose
when they teach. Check the relevant method in [`engineering.md`](engineering.md).

- **Hedging.** **Detect:** stacked qualifiers softening a claim the writer clearly believes — "it seems
  that perhaps this might arguably…". **Fix:** state it. The house voice is confident; it does not perform
  uncertainty.
- **Absolutism with no caveat.** **Detect:** a sweeping claim ("this always works", "never fails") with no
  acknowledged limit. **Fix:** pair confidence with an explicit caveat, in the exemplar cadence — "YES,
  with an important caveat" / "But it is not a silver bullet." Add the real limit right after the claim.
- **Abstract claim with no concrete anchor.** **Detect:** a generalization that arrives before (or
  without) any instance — a number, a named event, a worked example. **Fix:** put the anchor first. The
  voice earns the abstraction with the instance ("72 minutes", "the CrowdStrike outage", the Ship of
  Theseus), never floats it alone.
- **Register drift — jargon where a plain word would carry it.** **Detect:** an inflated or abstract word
  doing a job a common word does better. **Fix:** reach for the plain word ("pickle", "silver bullet")
  when it carries the idea, and the exact technical term only when the plain word won't.
- **Abstract paraphrase of a concrete operation.** **Detect:** the prose describes a concrete engineering
  action through abstract nouns, nominalizations, or metaphor when it could name the actor and operation
  directly. Common signals include abstractions made grammatical actors (*authority binds*, *evidence
  acquires consequence*, *the mechanism carries authority*) and vague verbs such as *make effective*,
  *operationalize*, *instantiate*, or *realize* where a more exact verb is available. **Fix:** ask *what
  actually happens?* Name the actor and use that verb: the permission forbids, the validator checks, the
  test produces evidence, the gate rejects, the environment enforces. Keep the abstraction only when the
  abstraction itself is what the passage is reasoning about.
- **Missing direct address where it would help.** **Detect:** instructional prose that lectures past the
  reader when a "you" would land it. **Fix:** address the reader once, at the point that matters ("You'll
  hit this the first time two agents share a worktree"). Keep it occasional — constant second-person turns
  preachy.

## Pass 3 — House style (the writing-style rulebook)

The house rulebook — the writing-style discipline (active voice, say-it-once, cut-qualifiers,
describe-don't-sell). Each item below is a named rule in that discipline.

- **Passive / actor-less voice.** **Detect:** "Y is what X does", "the record's correctness is what the
  reclaim trusts", any subject that is not the actor. **Fix:** "X does Y" — name the actor, use the strong
  verb. "The reclaim trusts the record."
- **The "X *is* a Y" copula.** **Detect:** an equative sentence that stalls on "is a / are a". **Fix:**
  reach for the verb that says what X *does*. "The pre-commit hook gates every commit," not "the
  pre-commit hook *is* a gate." Keep the copula only when the identity claim itself is the point.
- **Restating without further work.** **Detect:** an announcement of importance, a closing sentence
  that only repeats the paragraph, or sections repeating the same claim. **Fix:** cut the empty
  restatement. Keep repetition that tests a distinction, develops intuition, connects ideas, or helps
  the reader apply them. Before shortening textbook prose, identify what the reader would now have
  to infer; before expanding it, identify the question the addition answers.
- **Bare qualifiers.** **Detect:** *very, quite, essentially, arguably, reliably*, "the whole point", "the
  heart of". **Fix:** delete them. Keep *precisely because* / *exactly when* only where they sharpen a
  causal claim.
- **Fluffy adjectives (the economy / less-is-more rule).** **Detect:** a decorative modifier that adds heat
  but no checkable information — *powerful, seamless, robust, elegant, comprehensive, cutting-edge,
  sophisticated, blazing-fast, world-class*. Qualifiers weaken a claim; fluffy adjectives inflate it, and
  both are ornament the idea does not need. **Fix:** delete the adjective and let the mechanism carry the
  claim ("a validator that checks output ⊆ input", not "a powerful validator"), or replace it with an
  adjective the reader can check (*idempotent*, *148-line*, *at-least-once*). Ornamental language is reserved
  for a genuinely persuading blog or keynote and used sparingly even there; in repo prose flag it. Grounds:
  [`voice.md`](voice.md) §"Economy — less is more".
- **Reflex labels.** **Detect:** "load-bearing" and similar filler labels used by habit. **Fix:** the
  precise term — *central*, *authoritative*, *the weak point*, *essential*.
- **Verb borrowed from the wrong domain.** The house rule says name the actor and pick the verb that says
  what it *does*; the failure mode is picking a vivid verb from a neighbouring field whose connotations
  the engineering claim cannot support. **Detect:** biological or agentive verbs for mechanical processes
  (*governance* that *emerges*, drift that *infects*, a model that *learns* when it is regenerated), or
  physical-force verbs for logical relations (a lint that *crushes* a class, a gate that *fights* drift).
  Enforcement is the recurring one: a gate that *refuses* is accurate, a gate that *prevents* claims more
  than any single control delivers. **Fix:** the mechanical verb — *refuses*, *admits*, *records*,
  *re-derives*, *accumulates*. Keep a metaphor you can defend literally, and cut the rest.
- **Selling / crowning.** **Detect:** "the best", "the highest-leverage", "every project should adopt
  this", or the prose commenting on its own novelty or thinness. **Fix:** state the mechanism and the
  failure it kills. Let the reader judge value.
- **Structure mismatched to the reader's work.** **Detect:** parallel items buried in prose, or a
  developed explanation broken into bullets that hide the reasoning between them. **Fix:** use lists
  for alternatives, sequences, or lookup; use connected paragraphs when each sentence develops the
  last. Paragraph length alone does not establish a defect.

## Pass 4 — Structure & flow

Read the passage as a whole, top to bottom.

For textbook prose, also check the teaching sequence: has an example supplied the needed intuition,
and does each qualification matter at this point? Preserve conditions that keep the claim true.
Defer exceptions that the reader cannot yet use, or place useful secondary detail in a footnote or
inset. Follow the repository's archival rules when removing substantive material.

- **Weak transitions.** **Detect:** paragraphs that jump with no connective logic, or lean on "Moreover /
  Furthermore / Additionally" as filler glue. **Fix:** open each paragraph with the claim that follows
  from the last; cut the filler adverb.
- **Non-parallel headings.** **Detect:** a heading set that mixes grammatical shapes (one noun phrase, one
  imperative, one gerund). **Fix:** pick one shape and apply it across the set.
- **Sections restating each other.** **Detect:** two sections (e.g. an intro and a "why it matters") that
  make the same point in different words. **Fix:** merge them, or sharpen each to a distinct job — the
  house rule is that Motivation, "Why it's not just", and the closing each land a *different* point.
- **Cross-document duplication.** **Detect:** a passage that appears near-verbatim in a *sibling* doc (a
  landing page and a README, two overlapping guides). Each reads clean in isolation, so the per-passage
  passes above miss it. **Fix:** this is a **[DESIGN] drift hazard**, not a per-passage rewrite — flag it to
  single-source the shared text (generate both copies from one constant), because an edit to one copy won't
  propagate to the other and they silently diverge.
- **Buried lede.** **Detect:** the main claim arriving in the third paragraph after setup. **Fix:** lead
  with the frame, then support it.
- **Self-narrating structure (the artifact as actor).** **Detect:** a sentence whose subject or pronoun
  is *a part of the document itself* — "it" / "its pages" standing for the chapter, "this chapter carries
  …", "the insets it gives you", "the section below hands the reader" — so the text narrates its own
  apparatus (chapter, page, section, inset, figure) as an actor doing something *for the reader* instead of
  just delivering the content. Canonical tell: a bare "it"/"its" that refers to the artifact-part rather
  than to a subject in the writing. Example: *"So it carries the concept insets a reader needs to read its
  model pages: what an automaton is, safety versus liveness, …"* **Fix:** delete the meta-commentary and
  state the content directly — name the ideas and let the apparatus do its job silently: *"…become
  predicates over an order of events. That step-up pulls in a cluster of ideas: what an automaton is,
  safety versus liveness, …"* **Not** a blanket ban on signposting: "the rest of this chapter defends
  this", "see the appendix", "the figure below" are fine. The anti-pattern is narrowly (a) a pronoun that
  stands for a structural part *as an actor*, and (b) narrating the apparatus (the insets/pages the
  document "carries") when you could just present the thing.
- **Trailing remark that trails (one thing well; clean endings).** **Detect:** a chapter or section whose
  CLOSING wanders off its subject — a final paragraph that opens a *new* topic, tacks on a loosely-related
  afterthought, or names something the book won't cover, then peters out without landing the section's own
  point, referencing a related chapter, or segueing to the next. The tell is an ending that *introduces*
  rather than *concludes* (a last paragraph that starts a whole new subject and closes on "a treatment this
  book does not attempt"). Its sibling: a chapter trying to do *two* things — its own subject plus a
  bolted-on aside that belongs elsewhere. **Fix:** a chapter does ONE thing well. Move the aside into a
  **footnote / sidenote** (the `>`-aside), or cut it, or turn the ending into a real close — land the
  chapter's point, reference a related chapter by name, or segue to the next. An ending may point onward,
  but it must *conclude*, not merely trail.

## Pass 5 — Visualization

Ask whether a picture would carry the content better, and whether any picture already present is the right
kind and readable. Grade against [`../drawing/diagrams.md`](../drawing/diagrams.md) (diagram vocabulary + realization
rule). This pass applies to any passage that describes a shape, and to any passage that already has a
diagram — not only catalogue entries.

- **A diagram is warranted but missing.** **Detect:** a wall of prose describing a *shape* — an
  architecture, a multi-actor interaction over time, a lifecycle with states, a data schema, a branching
  procedure. Prose that spends three-plus sentences tracing "A connects to B, which calls C, which returns
  to A" is carrying a shape the reader has to reassemble in their head. **Fix:** draw it. Add the diagram
  type that fits the shape (per `../drawing/diagrams.md`: structure→C4/component/deployment, behavior→sequence/
  state/flow, data→ER/class), and cut the prose down to the frame plus the diagram's takeaway.
- **Wrong diagram type.** **Detect:** a diagram whose type fights its content — a flowchart drawing a
  lifecycle (its "steps" are really states), a sequence diagram for standing structure, a schema where an
  interaction was meant. **Fix:** swap to the right type. Ordered actor messages → sequence; one entity's
  states → state; standing parts → component; persistent data → ER. A flowchart used where a state diagram
  belongs is the most common miss.
- **Bespoke SVG where Mermaid would do.** **Detect:** a hand-authored HTML/inline-SVG diagram whose layout
  is an ordinary graph, sequence, or state shape Mermaid can lay out — with no stated reason for the drop.
  **Fix:** rewrite it as a fenced `mermaid` block (text-authored, renders in Markdown, diffs like code).
  Keep bespoke SVG only for a geometry Mermaid can't express (the catalogue's own "Y" figure) — and note
  the reason.
- **Over-elaborate diagram / chartjunk (the less-is-more rule).** **Detect:** a diagram carrying more than
  the idea needs — a C4 four-box context where an "A → B → C" flow says the same thing, a two-or-three-node
  picture that is really one sentence, or ornament that decorates without informing (gratuitous color or
  gradients, 3-D bevels, drop shadows, redundant gridlines, a legend for two colors a label would name).
  **Fix:** reduce to the simplest form that still reads as the thing — Picasso's *Bull*, cutting each mark
  the idea can spare; strip the chartjunk to Mermaid's plain default; collapse a diagram-of-a-sentence back
  to the sentence. Grounds: [`../drawing/diagrams.md`](../drawing/diagrams.md) §"Less is more — the simplest
  form that carries the idea".
- **Inaccessible diagram.** **Detect:** labels too small to read or distinctions carried by color alone;
  no alt text / description (`accTitle` / `accDescr` for Mermaid, `<title>`/`<desc>` + `aria-labelledby`
  for SVG); or an interactive SVG with clickable children marked `role="img"` (which hides them) instead
  of `role="group"`. **Fix:** enlarge labels and add a non-color channel; add a description stating the
  diagram's *content* and takeaway; switch an interactive SVG to `role="group"`. Test by reading the alt
  text alone with the picture hidden — if it doesn't convey the point, the diagram is decoration.

## Pass 6 — Interpretability (catalogue entries and book prose)

Skip this pass for agent-facing docs. Run it on catalogue entries and on book prose, against the
**interpretability principle** — the text must stand alone to a reader with no access to the parent repo.
The two surfaces share the principle and fail it differently, so the entry rules come first and the
book-prose rules follow.

- **Dangling paths into unshipped trees.** **Detect:** a path into `services/…`, `deploy/…`, `docs/…`,
  `talks-and-notes/…`, or a `` `filename.py` `` this repo doesn't ship. **Fix:** describe the artifact by
  role and shape — "a host-level flock wrapper that serializes the test runner", not the filename.
  Intra-catalogue links (`../<role>/<family>/<mechanism>.md`) are fine — they ship.
- **Bare rule-number citations.** **Detect:** "rule #46", "#29a", any bare `#N`. **Fix:** state the rule's
  *content* — "a project rule that a new event-bus topic must ship an observability entry."
- **Artifact-by-unshipped-filename instead of by role.** **Detect:** the mechanism explained *through* a
  concrete file the reader can't see. **Fix:** state the conceptual mechanism; name a real artifact at
  most once, for grounding, in a way that stays understandable without it.

**Book prose.** A chapter has a reader who started at page one, so its interpretability failures are about
what that reader has been *given* rather than about shipped paths. The three above still apply; these are
the ones a chapter fails on its own:

- **An unintroduced referent.** **Detect:** an acronym, a named artifact, a role name, or a numbered
  entity used before the chapter defines it — including one defined in a *later* chapter. Check earliest
  occurrence against definition site; captions and point summaries count as occurrences. **Fix:** define
  at first use, or demote to a description. A forward reference is legitimate only when it is marked as
  one.
- **A measurement without its window.** **Detect:** a count, cost, or rate given without the observation
  period that produced it, or a series figure whose cutoff the prose never states. **Fix:** name the
  window where the number first appears. A figure from a dated mining pass is a snapshot — say so, and say
  when.
- **Precision beyond provenance.** **Detect:** four or more significant figures beside a hedge
  ("about 32,039"), or a derived ratio quoted tighter than its inputs. **Fix:** carry the hedge or the
  digits, not both.

## Pass 7 — Reality-claim registration (book Discussion / Future prose)

Run this pass only on **book prose that argues about the world** — the Discussion, Implications, and
Future-work material (the Ch-6 backmatter, the end-of-part syntheses, any passage that reaches past the
DocAble case). Skip it for catalogue entries and for tutorial/reference prose that only explains the
apparatus.

**Why this pass exists.** The book carries a mechanized substantiation check: it reads the registered
claim universe (the argument spine + the theory nodes) and flags any registered reality-claim that has no
backing and no honest speculative frame — a **soapbox** claim. That check only sees *registered* claims. A
sweeping assertion sitting in Discussion prose, in no model, is invisible to it. This pass is the human
half of the loop: **it finds the unregistered reality-claims the mechanized check cannot see, so they can
be registered.** Once a claim is registered — with a frame and a backing — the mechanized check holds the
line on it thereafter. The audit finds the orphan; the model keeps it honest. Soft finds it, hard holds it.

**Detect.** Read the passage for a **sweeping claim about the world** — a statement asserted as fact that
reaches beyond the DocAble case and beyond the literature the passage already cites. Three shapes recur:

- **Historical / causal.** A claim about *why* something in the field happened — "the movement arose
  because…", "the field spent decades doing X". It asserts a cause or a history, not an observation of this
  project.
- **Empirical / prevalence.** A claim about what is *generally* true across the field — "practices of this
  kind fail under pressure", "this rarely shows an effect". It quantifies or generalizes over cases the book
  did not measure.
- **Verb-mismatch.** A claim whose verb over-reaches its evidence — prose that says a source *establishes*
  or *proves* something the book's own model records as *convergent* or *situating* evidence. The verb
  claims more than the backing licenses.

For each candidate, confirm one of two things holds, or flag it:

1. It is **registered** in the claim model with a `frame` and a backing — a DocAble datum, a literature
   citation, or a lived field note.
2. It carries an **honest frame in the prose itself** — offered as a hypothesis for replication, scoped to
   the single case, or hedged as a possibility / the author's stated reading.

If neither holds, it is a **soapbox orphan**: a reality-claim, asserted flat, backed by nothing and hedged
by nothing, invisible to the mechanized check. That is the finding.

**What counts / what doesn't.** Aim the pass; do not let it fire on ordinary prose.

- **Counts:** a sweeping historical, empirical, or causal assertion about the field or the world — the
  three shapes above. The test is *"does this assert something a reader could dispute on the evidence, that
  the passage does not back or hedge?"*
- **Does not count:** ordinary connective prose ("so the next section turns to…"); definitions and
  restatements of the book's own terms; a claim already backed by a citation or datum in the same passage; a
  claim already hedged in the prose ("I read this as…", "a hypothesis this case cannot settle", "on this one
  project"); and the author's openly-marked standpoint ("the claim I want to make loudly is…") — that last
  is a *knowing* reality-claim, not a hidden one, but note it so the author can decide to register it as
  such (see the fix).

**Fix.** A soapbox orphan is registered or reframed — three moves, the author's call which:

- **Cite it.** Add a literature citation (or a DocAble datum) that backs the claim, then register the claim
  in the model with that citation bound as its backing. The claim keeps its `reality` frame because it now
  has evidence. Best when the claim is load-bearing and a real source exists.
- **Hedge it.** Reframe the sentence in the prose as offered / single-case / a possibility / the author's
  reading, and register the claim with the matching non-`reality` frame. Best when no clean source exists
  but the claim earns a place as an offered idea.
- **Register it loud, or cut it.** If the author means to assert it flat with no external source, register
  it as a `reality` claim and accept that it shows on the soapbox report — the report is a visibility tool,
  not a gate, and a knowingly-owned assertion sitting there is honest. If it earns neither a cite nor a
  frame nor an owned standpoint, cut it.

**Report shape.** Fold soapbox-orphan findings into the audit report's **first tier** (Correctness &
interpretability). Each finding: quote the sentence, name which of the three shapes it is, and state the
fix as one of the three moves above. A soapbox orphan is a correctness finding, not a voice nitpick — it is
a claim the book asserts and cannot yet stand behind.

## Inset audit — the two-track book chapters

Run this book-specialized check when a chapter contains a background primer or worked-case inset
([`document-types.md`](document-types.md) §"Pedagogical insets"). Read the chapter once without its optional
insets and once with them. For each inset, ask the seven questions:

- **Useful here?** Does this background or case help with the engineering question at this point?
- **Visibly separate?** Is it boxed as a second reading track?
- **Skippable?** Without the inset, do the mainline's explanations, referents, and transitions still make
  sense? Pay particular attention to the first paragraph after the inset.
- **Context complete?** Can the intended reader follow the inset without prior knowledge of the background
  or subsystem it introduces?
- **Focused contribution?** Does a primer teach a usable concept, or a worked case develop related
  engineering questions, without becoming a survey or product inventory?
- **Operationally sound?** Is the simplified account operationally sound — scoped, and teaching no false
  operational rule? This question is the audit hook for the [`voice.md`](voice.md) §"Teach the curious
  engineer" classifier: a simplification that leaves the reader a *wrong* rule is a **correctness** finding
  (first tier), not a voice nitpick; a merely-imprecise-to-a-specialist account is fine once its scope
  clause is present.
- **Adds explanatory work?** On the full reading path, does each return add evidence, a distinction, or
  reasoning? Check especially for repeated conclusions and qualifications after successive examples.

**Fix.** A "no" on *useful / visibly-separate / focused* calls for a placement or shaping change. A "no" on
*skippable / context-complete* means the reading paths need repair: restore missing explanation or name a
referent in the mainline, or introduce the needed context in the inset. A "no" on *operationally sound* is a
correctness break — scope the simplification or fix the false rule. A "no" on *adds explanatory work*
calls for removing repeated assertions while preserving the concrete case and any new reasoning.

---

## Prioritization — rank the findings

Report findings hardest-first. A voice nitpick on a sentence that also fails interpretability is noise
until the interpretability break is fixed.

1. **Correctness & interpretability (blocking).** Anything from Pass 6 — dangling paths, bare rule
   numbers, unshipped-filename dependence — plus any factual or logical error you spot, plus an
   **inaccessible diagram** from Pass 5 (a picture a reader can't perceive fails the same "reaches its
   reader" bar). These break the passage for its actual reader.
2. **Voice & tells (substantive).** Pass 1 density findings, Pass 2 voice/register mismatches, and the
   **communication-mode** findings from Pass 5 (a shape buried in prose that a diagram should carry, or
   the wrong diagram type). The prose reads as machine-generated, off-register, or picture-starved; fixing
   these is the main editorial work.
3. **House-style & structure (polish).** Pass 3 and Pass 4 — copulas, qualifiers, transitions, headings —
   plus the **bespoke-SVG-where-Mermaid-would-do** finding from Pass 5. Real but lower-stakes; batch them.

Within a tier, order by how much the fix improves the passage, not by reading order.

**Final precision check.** Could any sentence become both more precise and easier to read by replacing an
abstract formulation with the concrete actor, object, and operation? If so, that is a Pass-2 fix — name the
actor and its operation (*the gate rejects*, *the validator checks*), and keep the abstraction only where
the abstraction itself is the subject.

## Output format — the audit report

For a proposal-only review, leave the manuscript unchanged. Group small independent hunks by chapter
or section, with an exact source anchor, original, replacement, reason, and priority. Record the
reviewed scope, chapter-level concentration, and a final terminology, evidence, and scope check.
Mark effective passages **keep** separately. A review artifact is not permission to apply its edits.

For a consolidation review, also record the **canonical concept or supporting passage**, the
**explanatory contribution preserved or removed**, and the **net word change** for each proposal.
Classify recurrences using the seven functions in [`textbook.md`](textbook.md#consolidation-across-a-book).
Read foundational chapters in isolation before treating their existence as permission to compress
later chapters. Check callbacks against the needs of a reader who does not remember the earlier
wording. No reduction quota applies.

Emit a report in this shape. Model it on a good editorial review: specific, actionable, quote the before
and give the after.

1. **Verdict — one line.** A single sentence: overall grade plus the dominant problem. *"Solid argument,
   but em-dash-heavy and voiced too abstractly — anchor the claims and vary the punctuation."*
2. **Findings — a prioritized list**, hardest-first per the ranking above. Each item has exactly three
   parts:
   - **Location** — a quoted snippet or a section/line reference so the fix is unambiguous.
   - **Problem** — which pass caught it and why, in one clause.
   - **Suggested rewrite** — the concrete *after*. Quote the before, give the after. Don't say "vary the
     cadence" — show the rewritten sentence. For a Pass-5 finding the *after* is the concrete diagram:
     name the type and give the Mermaid source (or the `role`/alt fix), not just "add a diagram."
3. **What works — keep.** A short list (2–4 items) of what the passage does well, so a revision doesn't
   sand off its strengths. Name the specific move — "the CrowdStrike anchor in ¶2 earns the abstraction;
   keep it."

Keep the report as long as the findings warrant and no longer. If the passage is clean, say so in the
verdict and list only the "keep" items.

## Worked example (before → after)

**Before:**

> The gate is a mechanism that is essential to the pipeline. It blocks bad commits — it catches lint
> failures — it stops broken tests — and it is the load-bearing defense of the whole system. It is very
> reliable and arguably the best part of the design.

**Audit:**

- *Verdict:* Off-voice and tell-heavy — copula, dash-run, bare qualifiers, and selling in three
  sentences.
- *Finding (voice/tells):* "It blocks… — it catches… — it stops…" is a dash-joined tricolon on one beat,
  and the sentence stacks three dashes. → **Rewrite:** "It blocks bad commits: it catches lint failures
  and stops broken tests before they land."
- *Finding (house style):* "is a mechanism that is essential", "load-bearing defense", "very reliable",
  "arguably the best" — copula, reflex label, bare qualifiers, selling. → **Rewrite:** drop them; state
  what it does.
- *Keep:* the three concrete failures it catches (lint, tests, bad commits) — that specificity is good;
  just don't list them as a dashed tricolon.

**After:**

> The gate blocks bad commits: it catches lint failures and stops broken tests before they land. When it
> fires, a regression that would have shipped never leaves the developer's machine.
