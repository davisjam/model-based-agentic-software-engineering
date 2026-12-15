# Review C — follow-up decisions and exact copy

15 December 2026. **C01–C18, the two approved mixed recasts, and the author’s final C38/C39/C41 revisions are landed.** The author’s latest objections supersede earlier recommendations. No absent C20–C43 proposal has been reconstructed from its number.

The writing guide now protects technical qualification, teaching, rhetorical organization, professional argument, and memorable authorial voice. The supplemental occurrence map will assess cumulative rhetorical patterns without a numerical cut target.

## Protected sites

| ID | Site | Decision |
|---|---|---|
| C19 | §2.1 — the printer | Preserve the engagement with safety concerns. Chapters 1–2 establish the author's credibility and interpretation of the field. |
| C22 | IBM delegation anecdote | Preserve the callback to the definition of engineering; it applies the definition to broader delegation. |
| C23 | §3.2 — constructing models with agents | Preserve the conclusion: agents can help develop both the models and their evaluation machinery; the engineer judges adequacy and establishes requirements. |
| C31 | §3.6 — one comprehensive model | Preserve the reasonable question and memorable comparison with the implementation. |
| C32 | §3.6 — connecting DocAble models | Preserve the sentence that orients the reader to what the examples demonstrate. |
| C33 | §4.6 — transition to Chapter 5 | Retain the original paragraph, including its opening frame. Either wording was acceptable; no recast is needed. |
| C35 | Figure 2.2 | Preserve the explanation that internal structure is omitted because it is not yet relevant. It demonstrates purposeful reduction before teaching its vocabulary. |
| C37 | §3.2.1 — modeling repertoire | Preserve the task, recommendation, and justification: engineers should select useful established modeling techniques. |
| C40 | §4.3 — instructions in context | Preserve the concise conclusion to the examples. Memorable synthesis is useful teaching. |
| C43 | §4.5.3 — control portfolio | Preserve the topic sentence and whole paragraph. It transfers the Modeling Principle from the product to its engineering environment. |

## C38 — Semantic commitment and EARS

Source: [part3/3.2-constructing-and-using-engineering-models.tex](../latex/sources/part3/3.2-constructing-and-using-engineering-models.tex#L144).

**Original**

> We obtain these capabilities without pretending that the prose in every slot is a formal specification.

**Landed after final author review**

*We can thus mechanize selected analyses while retaining natural language to express the required behavior.*

Replace only the last sentence of the registry paragraph. The existing explanation of trigger, response, domain knowledge, and mechanically checked references remains. The following paragraph develops the consequences for Alignment.

## C39 — Connecting models to evidence

Source: [part4/4.1-from-engineering-models-to-enforcement.tex](../latex/sources/part4/4.1-from-engineering-models-to-enforcement.tex#L111).

**Original**

> These mechanisms can detect changes that break known model--implementation relationships without requiring an engineer to rediscover those relationships manually. Their assurance remains limited by the relationships represented and the evidence obtained. Where that evidence is adequate, we can require the checks to pass before accepting a change.

**Landed after final author review**

*These mechanisms can detect changes that break known model–implementation relationships without requiring an engineer to rediscover those relationships manually. A source-level dependency check, for example, may miss a connection from Reporting to BillingDB established through generic networking. We must therefore consider both what the model represents and what the checking machinery can observe. Where the evidence is adequate, we can require the checks to pass before accepting a change.*

Retain both limits: what the model represents and what the checker can observe. The example illustrates the latter; §4.2.1 develops the bypass and complementary mechanisms.

## C41 — Establishing known requirements

Source: [part4/4.4-governance-conversion.tex](../latex/sources/part4/4.4-governance-conversion.tex#L42).

**Original**

> Some engineering requirements are known before implementation begins. We can represent a required output format with a schema, a forbidden dependency with an architectural model and checker, or a permitted lifecycle with a state-transition model. Permissions and narrow interfaces can restrict operations whose consequences we already understand.

> Establishing these mechanisms in advance can be worthwhile when a violation would be costly or when the requirement will need to be evaluated repeatedly. \magevalue{chapter:one-problem-many-models} examines how engineers choose which protections to establish before undertaking a transformation.

**Landed after final author review**

*As we progressively determine a product (Section 1.3), we can establish machinery to preserve the requirements we have settled. Schemas can constrain output formats, architectural checkers can protect component boundaries, and state-transition models can govern lifecycles.*

*Establishing these mechanisms before implementation is particularly worthwhile when a violation would be costly or when the requirement will need to be evaluated repeatedly. Chapter 5 examines how engineers choose which protections to establish before undertaking a transformation.*

Apply Chapter 1’s progressive determination to governance machinery. The source retains symbolic references to §1.3 and Chapter 5.

## Closure

Review C is closed subject to acceptance of a fresh PDF. The supplemental occurrence map is a reference for conceptual reuse; it does not authorize further rhetorical subtraction.
