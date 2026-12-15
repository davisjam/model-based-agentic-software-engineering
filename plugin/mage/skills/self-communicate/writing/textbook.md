# textbook.md — the engineering-textbook register

Use this resource when writing or reviewing an engineering book or sustained technical explanation.
The reader is a technically capable engineer learning the argument. The prose should develop the
reasoning needed to understand and apply an idea, including the mechanisms, alternatives, costs,
and judgment that make it useful. [`document-types.md`](document-types.md) governs the larger arc;
this resource governs the teaching within it.

## Develop the reasoning

Connected paragraphs usually carry the argument. Give each paragraph a job and develop it through
explanation, mechanism, example, or consequence. Connect it to the question the reader has reached.
Start with a problem, question, example, or claim according to what makes the idea intelligible.
A definition may follow the intuition that gives the reader a reason to need it. Reference entries
and glossaries still begin with their definitions.

Preserve precise technical terms and use ordinary syntax around them. Name the actor and what it
does: a validator compares documents and fails a job when content is missing. An abstraction earns
its place when the reasoning needs it; abstract wording that hides an operation does not.

First person can expose an engineer's decision. Direct address can guide an inference. A question
can introduce a real design problem, and a list can make alternatives comparable. Use these when
they teach; neither impersonal prose nor continuous prose is an end in itself.

Use literature to develop the engineering explanation. Synthesize a body of work through the shared ideas
the reader needs, with representative citations at the claims they support. Attribute borrowed concepts
and vocabulary. Use individual studies or products when their specific results or mechanisms matter.
In a teaching passage, close with what the engineer can understand or do; reserve arguments about the
book's novelty or durability for a place where those questions are actually at issue.

Place citations before terminal punctuation throughout the manuscript, including prose, captions, insets,
and footnotes. In native LaTeX, separate a citation from the preceding text with a nonbreaking space,
as in `word~\citep{key}.` Use `~` before narrative citation commands such as `\citet{key}` as well.
Preserve citation targets and ordering.

## Judge length by explanatory work

Before shortening, ask **what must the reader now infer?** Keep intuition, worked examples,
transitions, and deliberate repetition that helps the reader test, connect, or apply an idea.
Returning to the same example can expose a different distinction. Cut repetition that merely
asserts the same claim again, along with ornament and announcements of importance.

Before expanding, ask **what question does this addition answer?** More prose earns its place by
resolving a difficulty or preparing a later inference. Do not add every qualification a specialist
could demand. Keep qualifications that change the claim or the engineering decision beside it;
move secondary detail to a footnote or inset, or defer it until the reader needs it. Preserve the
conditions of a simplified model so the explanation does not teach a false rule.

Increase density as the reader learns the vocabulary. Use established names without re-teaching
them, while explaining new relationships and new reasoning. A later chapter can rely on an earlier
definition; it still owes the reader the steps of its new argument.

## Terseness and instructional framing

Prefer plain, forceful expression of sophisticated technical ideas. Do not achieve terseness by
removing the subject of an argument, a technical distinction, or framing that helps the reader
understand what follows. Preserve useful references to engineering artifacts, named questions,
and established concepts. Do not rewrite sound academic prose merely to make it more conversational.

A brief, memorable conclusion can help the reader retain an elaborate argument once the surrounding
exposition has established its meaning. Preserve humor and occasional emphatic punctuation where they
arise naturally from the author's voice; do not manufacture aphorisms or impose a uniform rhetorical style.

Preserve systematic instructional organization. Establish a recurring teaching pattern explicitly,
then rely on it. Use subsequent transitions to recall earlier material, pose the next engineering
question, or explain what the reader will learn that is new.

## Consolidation across a book

Review the reader's accumulated knowledge as well as the local passage. First read a foundational
chapter in isolation: does it establish the concepts clearly, with enough reasoning and appropriate
examples? Then trace those concepts into later chapters. Distinguish seven kinds of recurrence:

- **Introduce:** establish an idea the reader has not encountered.
- **Invoke:** use an established concept without teaching it again.
- **Refine:** add a distinction or qualification.
- **Apply:** use the concept to address an engineering problem.
- **Substantiate:** supply evidence or experience.
- **Synthesize:** connect established ideas.
- **Repeat:** reproduce reasoning the reader already possesses without further explanatory work.

The last is the principal consolidation candidate. Shared vocabulary or subject matter alone does
not establish redundancy. A classical foundation can support a later account of changed economics,
a construction method, an engineering episode, a theoretical relationship, or a professional implication.
State enough of the foundation to make that new contribution intelligible; do not require perfect recall.

Retain passages that translate an established principle into practical responsibilities under new
circumstances. This is productive reuse even when the principle is familiar. Replace a repeated
definition with a brief callback where appropriate, while preserving the application that explains
what the reader must now understand, decide, or do.

**Protect the teaching and voice.** Preserve firsthand engineering experience, humor, worked analyses,
necessary technical distinctions, actual accomplishments, and the book's methodological ambition.
Give a hypothetical a specific job: an inference the reader could not otherwise make easily. Review
clusters of examples for context-switching cost. No numerical example quota or proportional chapter
reduction applies. Do not replace an account of work actually performed with hypothetical capability,
or turn an author's reflection into an unsupported training regimen.

**Consolidate qualifications by function.** Keep a qualification that makes the local claim true,
introduces a new failure mode, changes the engineering decision, or governs interpretation of evidence.
Compress repeated cautions already established. A qualification included only to sound less confident
is a deletion candidate. Preserve the conditions of simplified models and the limits of comparative
measurements; technical honesty does not require an inventory of everything the author has not done.

**Audit the combined explanatory apparatus.** Read openings, Key Ideas, figures, captions, worked
analyses, Lessons, and summaries together. Each should contribute orientation, reasoning, interpretation,
transfer, or synthesis. Remove duplicate conclusions and announcements; retain transitions that carry
the argument. Main text develops concepts, decisions, and essential evidence. Insets offer optional
background or depth; footnotes carry minor asides or secondary qualifications. Preserve the standalone
utility of reference appendices even where they recall material from the main text.

**Make the editorial effect reviewable.** For each proposed consolidation, identify the canonical
concept or supporting passage, what explanatory contribution is preserved or removed, and the net
word change. Resolve overlapping proposals before applying them. Archive removed substantive prose
under the repository's cutting-room-floor convention. Word and page changes describe the result;
they are not targets. After consolidation, read continuously for reasoning, transitions, terminology,
and whether a new reader can still learn the subject.

## Intellectual confidence and respect for the reader

Target unnecessary defensiveness, not rhetorical redundancy. Protect five functions of prose:
technical qualification preserves accuracy; pedagogical explanation supports understanding;
rhetorical organization helps a reader follow the argument sentence by sentence; professional
argument establishes trust in the author's judgment; memorable formulations and authorial voice
support retention and engagement.

Protect topic sentences even when the supporting sentences imply their claim. If an opening
repeats the preceding paragraph, consider making it more specific rather than deleting it.
Preserve callbacks that apply an established conceptual framework, reasonable anticipatory
questions, and concise sayings that give a developed principle a memorable form. An early example
can prepare a methodological distinction before its terminology is introduced. Applying a familiar
principle to a new engineering object or level of abstraction is transfer, not mere repetition.

Before recommending a cut, identify the sentence's function for a reader encountering the passage
in sequence. Read the paragraph without it and check its opening, development, conclusion, and
connections to its neighbors. Assess cumulative qualification at paragraph and section scale:
several individually accurate denials may communicate their distinctions more clearly through an
affirmative account of the engineering activity, decision, or consequence. Preserve conditions
that make a claim true and limitations that affect interpretation of evidence.

Respect the rhetorical purpose of each chapter. Foundational and motivational chapters may
anticipate reasonable objections to establish the author's credibility. Methodological chapters
teach distinctions and choices; case chapters discuss decisions and evidence; theoretical chapters
examine assumptions and alternatives. A professional conclusion should engage competing traditions,
concede where warranted, and argue for its position. Do not sanitize that debate into neutral
summary. The goal is a confident textbook and professional monograph, not a minimally redundant
technical specification.

## Calibrated editorial examples

These examples come from the MAGE introduction review of 3 November 2026. Item IDs record editorial
provenance; the examples are self-contained. Quoted excerpts reproduce the review text. Retention,
expansion, and deletion are all valid outcomes.

1. **Keep two paragraphs when the second teaches a distinction.** In `s11-database-freedom`, the
   author retained the database example beginning “Suppose a service needs persistent storage.”
   and the following paragraph beginning “Notice the distinction between unmodeled and free.”
   The first works through acceptable database alternatives. The second returns to that choice
   to distinguish an omitted obligation from a deliberate degree of freedom. Combining them
   would remove useful reasoning, even though the example repeats.

2. **Add intuition when notation alone asks too much.** In `13-reliability`, the approved explanation
   adds: “Remember, when you multiply fractions between zero and one, the product is smaller than
   any of the factors.” It then compares the agent's chance of implementing all features correctly
   across several feature counts and reliability levels. The preceding model states the independence
   assumption. The extra prose explains the equation's effect without presenting that assumption
   as a fact about all agent work.

3. **Replace an abstract operation with what happens.** In `14-together`, the original says
   “Alignment enforces selected obligations over realization.” The revision develops the connection
   through DocAble's content comparison: “The validator fails the job if the revised document is
   missing any of the original extracted content.” The added example makes enforcement intelligible
   while retaining Modeling and Alignment as the names of the concepts.

4. **Lead with the claim the reader needs to understand.** In `62-h4`, “Representation induction
   and innovation” becomes “Discovering new ways to model systems.” The opening states: “More
   capable agents may help engineers model systems in ways they had not previously considered.”
   The rest explains the possibilities and retains independent validation, maintenance cost, and
   comparison under the same resources and quality requirements. Plainness does not remove the
   hypothesis or its conditions.

5. **Place detail where it advances the argument.** In `13-enforcement`, a repeated enforcement
   subsection was removed and archived: the preceding example already demonstrates enforcement,
   and a later chapter develops the mechanisms. In `14-opening`, a useful qualification remains
   in a footnote: “Or at least, correctly enough that we can finish the job economically.” The
   footnote counts human cleanup and a more expensive model in completion cost. One edit defers
   material; the other preserves it where the reader can use it without losing the main thread.

6. **Keep the engineer's question when it explains the decision.** In `42-partition`, the revision
   explains that finer document chunks reduce memory use but lose semantic context and increase
   coordination cost. It closes: “I asked myself: why did so much of the document have to reside
   in the worker at all?” The question prepares the architectural change that follows. Replacing
   it with an impersonal summary would hide the reasoning behind the choice.

### Preface calibration: scope, precision, and authorial voice

The Preface review of 6 November 2026 supplies four further examples (settled copyedit
`de2ba6b5d`, including the author's decisions to retain wording). These illustrate judgment within
the register; they are not phrases to copy or exceptions to apply mechanically.

1. **State what the evidence contributes.** The revised evidence paragraph says: “DocAble provides
   depth about engineering decisions and their consequences; the industrial accounts provide
   variation across organizations and production environments.” That comparison explains how to
   read the evidence. The chapter reference then directs readers to its limits and supporting
   sources. Scope remains explicit without repeating a disclaimer after each claim. Likewise,
   the Kiro paragraph acknowledges an existing approach before stating the book's question:
   “how engineers preserve understanding and control as the system evolves.” In a preface,
   position the contribution through the problem it develops, with proportionate acknowledgment
   of prior work.

2. **Check whether a simpler phrase changes the claim.** The author retained “every act required
   to realize a system”: replacing *realize* with *implement* would narrow a statement that also
   concerns design, analysis, and validation. Conversely, “four recurring engineering activities”
   replaces wording that made the method sound like a fixed sequence. The revision explicitly
   says those activities need not occur in a fixed order. An editorial change to vocabulary or
   presentation can change the engineering account; compare meanings before judging fluency.

3. **Keep deliberate voice and useful enumeration.** The author retained “the most interesting
   thing about DocAble is not DocAble. It is MAGE.” Here the contrast redirects attention from the
   case to the book's subject. The Apple inscription example also retains its enumeration of
   architecture, requirements, and tolerances: those particulars explain which decisions can
   remain with the designer when realization is delegated. Neither a familiar rhetorical form
   nor a long sentence is sufficient reason to cut. Judge its work and its frequency in context.

4. **Give supporting material the right place in the argument.** Four engineering questions were
   removed from a terminology footnote and placed in the Chapter 1 opening. A useful comparison
   of context and models moved to §1.4, allowing the Preface section to close on engineering
   authority. These were placement decisions, not judgments that the passages were unnecessary.
   A footnote should serve its local explanation; a section's last paragraph should complete
   its argument. Preserve useful displaced material and check the transition at its destination.

## Review the teaching

Read the passage with its neighbors. Can the reader follow the reasoning, see what the mechanism
does, and judge when the choice is worth its cost? Compare what each retained, added, or removed
sentence contributes. Then run [`audit.md`](audit.md); its length and repetition heuristics are
prompts for judgment, not instructions to compress a developed explanation into a reference entry.

### Historical traditions and engineering mechanisms

Distinguish engineering mechanisms when their differences affect engineering decisions. Distinguish methodological traditions when their differences affect the argument. Otherwise, group related traditions and acknowledge their intellectual contributions through citations. Demonstrate command of the historical literature without requiring the reader to acquire that command as a prerequisite for understanding the methodology.

### Maintaining recurring examples

Introduce an illustrative system once. Later appearances should recall it, extend it, or examine a new property. Develop the example through engineering decisions: establish a requirement, introduce a representation, discover a failure, obtain evidence, or construct a control. Keep established requirements stable; when a mechanism protects only part of a requirement, distinguish that scope from the full requirement.

Distinguish simplified illustrations from production evidence, using the former to prepare readers for the latter. Preserve brief comparisons, anecdotes, and counterexamples: mentioning an object does not impose the same cognitive cost as introducing a worked system. Stop reusing an example when the application becomes contrived. Short reminders at substantial chapter boundaries help readers who may encounter the book over several weeks.
