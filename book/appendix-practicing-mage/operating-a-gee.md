<!-- GENERATED from book/latex/sources/appendix-practicing-mage/operating-a-gee.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

How does an engineering priority become work that an agent can perform and an engineer can accept? As an illustration, consider a request to improve PDF heading detection in DocAble. The objective is straightforward, but assigning it to an agent requires several engineering decisions. Which heading behaviors should improve? What existing behavior must remain unchanged? Which components may the agent modify? What evidence would establish that the change is acceptable?

[ref:practicing-priority-to-accepted-work] follows this assignment from priority to integrated work. The stages distinguish decisions that are easily conflated when an engineer simply asks an agent to implement a feature. The figure places acceptance at an integration-admission boundary; later completion or release checks may impose additional requirements. [ref:chapter:appendix-a-governed-delegation] gives the corresponding engineering blueprint for work orders, dispatch controls, completion evidence, and recovery; the procedure here concerns operating those mechanisms across an engineering assignment.

<!-- label: practicing-priority-to-accepted-work -->
<!-- figure: assets/priority-to-accepted-work.svg | *From priority to accepted work.* Engineering models inform the assignment and its acceptance conditions. An agent produces changes, but independent evidence determines whether they can be accepted. Interrupted or rejected work returns to repair or recovery without discarding durable results. [short: From priority to accepted work] -->

An engineering priority becomes an assignment only after the intended change and its acceptance requirements are sufficiently clear. For DocAble’s heading-detection example, the design identifies the behavior to improve, the representations and computations involved, and the existing document properties that must survive. The work order then selects a bounded part of that design, records dependencies, and supplies the relevant engineering context. Structural checks can establish that the assignment is well formed; they cannot establish that the proposed design is correct.

The implementing agent retains freedom over details not fixed by the design or its requirements. It may inspect additional code and models as its understanding develops, but the resulting change must be evaluated against the current acceptance criteria. A successful demonstration of improved heading detection is insufficient if the change also damages document structure. Independent checks and engineering review therefore examine both the intended improvement and the properties the change must preserve.

Acceptance and recovery are related but distinct decisions. A failed check may require a local repair or a revised design; an interrupted agent may leave useful commits and partial artifacts. Before redispatching, the engineer or orchestrator must identify which work remains valid and which requirements are unresolved. The workflow can return to earlier decisions without discarding durable results. [ref:chapter:appendix-a-governed-delegation] describes the machinery supporting these transitions.

### From a Brief to Accepted Work {#from-a-brief-to-accepted-work}

The heading-detection assignment illustrates what the dispatch brief must preserve. Prepare it from the current repository, not from a remembered account of the component. Four kinds of information make it usable:

- **Intended change and preservation.** Identify the heading behavior to improve, the existing behavior that must remain, and exclusions such as unrelated document mutations. Leave implementation choices open where they do not affect these requirements.
- **Engineering context.** Point to current source, the representation the component operates through, and relevant invariants. Require the agent to query the models and checks associated with its refined target files before changing them.
- **Acceptance evidence.** Specify evidence for the intended behavior, preservation requirements, and affected integration paths. Evaluate those properties independently of the implementation the agent happens to choose. Record unavailable evidence as an open question.
- **Budget and hand-back.** State when to stop and what to preserve: commits, completed checks, partial results, unresolved questions, and unmet requirements. An honest partial result supports a decision about further work; an unsupported completion claim hides that decision.

DocAble records the agent’s plan and progress in durable commit metadata. Early checks verify selected execution prerequisites, including the expected worktree and branch, before substantial work begins. These records help locate and recover work but do not establish its correctness. Completion review examines the integrated revision against the work order’s acceptance requirements. Failed or interrupted work returns with its unresolved requirements and reusable artifacts identified, rather than being assigned again from the beginning.

<!-- index-def: standing-context -->

Reusable skills can supply procedures, examples, and tools that recur across assignments. Keep the standing context small enough to remain useful, and retrieve richer material when the task calls for it. A procedure’s availability does not establish that an agent will invoke it or follow it correctly; consequential prerequisites and acceptance conditions may require separate checks. Research on deriving skills from execution traces and revising harnesses from execution evidence offers ways to propose improvements, whose assumptions and effects still need engineering review [cite: ni2026trace2skill;chen2026harnessfix;lin2026agentic].

The companion [epic](https://davisjam.github.io/model-based-agentic-software-engineering/downloads/EPIC-TEMPLATE-starter.md), [design-document](https://davisjam.github.io/model-based-agentic-software-engineering/downloads/design-doc-template-starter.md), and [dispatch-brief](https://davisjam.github.io/model-based-agentic-software-engineering/downloads/agent-brief-starter.md) starters supply field structures for these assignments.

### Maintaining Requirements and Their Evidence {#maintaining-requirements-and-their-evidence}

As the product grows, establish a requirements registry that lets engineers and agents investigate which requirements the engineering machinery addresses and what evidence supports them. [ref:6.2-inside-docables-software-factory:heading:requirements-and-engineering-traceability] describes how I progressively developed this capability in DocAble.

Begin with a population of requirements established independently of the available tests and controls. Give each requirement a stable identity, record its origin and scope, and connect it to the models, implementations, verification machinery, and controls associated with it. Distinguish these relationships: a mechanism intended to satisfy a requirement is not necessarily a mechanism that evaluates its satisfaction.

Investigate the relationships in both directions. Starting from the requirements, identify missing realization, evidence, and enforcement. Starting from the engineering machinery, identify mechanisms whose purpose has not been recorded or whose justification may no longer apply. Obtain the two populations independently; examining only the existing relationships cannot reveal what is missing from either end.

#### Establishing a Minimum Standard of Evidence {.unnumbered}

When an agent reports that it has satisfied a requirement, ask what evidence would justify accepting that claim. For requirements evaluated through tests, I would begin with five questions:

1.  Does the referenced test exist?

2.  Did it execute against the relevant revision?

3.  Did it exercise the behavior the requirement concerns?

4.  Would its assertions detect a relevant violation?

5.  Does the collection of tests cover the consequential cases of the requirement?

A test can exist without executing, execute without exercising the relevant behavior, and exercise that behavior without detecting its failure. A test that detects one violation may leave other consequential cases unexamined. For a requirement evaluated through testing, a minimum acceptance condition can be expressed as:

<!-- eq: \begin{aligned} \operatorname{AcceptableEvidence}(r) ={}& \operatorname{Current}(r) \land \operatorname{Passing}(r) \\ &\land \operatorname{Relevant}(r) \land \operatorname{Detecting}(r) \\ &\land \operatorname{SufficientCoverage}(r). \end{aligned} -->

Here the predicates concern the collection of evidence associated with requirement \(r\). Current evidence applies to the revision under consideration; passing evidence records successful execution of the identified tests; relevant evidence exercises the required behavior; detecting evidence can expose relevant violations; and sufficient coverage addresses the consequential cases. This condition concerns accepting a claim of satisfaction, not establishing a requirement or admitting it into the registry.

This is a standard against which to evaluate the evidence, rather than a promise that every predicate can be decided mechanically. Where tests are inappropriate, establish corresponding criteria for the analyses, inspections, proofs, or other evidence the requirement warrants. Record unavailable or inadequate evidence as an unresolved engineering question. An engineer may authorize proceeding despite such a gap, but the authorization does not establish that the requirement has been verified.

#### Progressively Strengthening the Machinery {.unnumbered}

Begin by making the relationships explicit. As the analyses become useful, establish machinery to repeat them and enforce selected properties. [ref:practicing-requirements-evidence] suggests a progression.

<!-- label: practicing-requirements-evidence -->
<!-- table: *Progressively strengthening requirements traceability and verification.* Establish the analyses that justify their cost, then govern the properties subsequent work must preserve. [short: Progressively strengthening requirements traceability and verification] -->
| **Capability** | **Practical starting point** |
|---|---|
| Structural traceability | Require stable identities and resolving references. |
| Bidirectional coverage | Compare independently obtained populations of requirements and engineering machinery. |
| Verification depth | Establish which kinds of evidence different requirements warrant. |
| Observed exercise | Record which tests ran and which relevant behaviors they exercised. |
| Verification adequacy | Examine assertions, consequential cases, and detection power; use mutation testing where appropriate. |
| Change governance | Require affected requirements and verification work to be addressed during subsequent engineering. |

When a requirement changes, investigate its relationships before reusing an earlier acceptance result. Identify affected models and controls, determine which evidence remains applicable, and record the required engineering work. A narrowed requirement may allow a control to be retired; a broader one may invalidate evidence that previously sufficed. Put the required revisions and judgments into the assignment. Similarly, when implementation changes, investigate whether its associated verification still exercises and evaluates the intended behavior.

Periodically revisit the requirements themselves against their originating needs and obligations. Complete verification of an inadequately specified product is not sufficient. The requirements registry, like the other engineering models, must remain subject to engineering judgment.

### Keep the Checking Process Operational {#keep-the-checking-process-operational}

Schedule validation according to the cost of obtaining evidence and the consequences of obtaining it late. In DocAble, expensive validation triggered after every merge overloaded the host. Separating its schedule from merge arrivals reduced contention, while inexpensive checks remained synchronous. {{sec:engineering-the-environment}} examines the engineering decisions and tradeoffs involved.

The operating process must also establish that scheduled checks actually execute and that their findings receive the intended response. In one DocAble configuration, a timer was declared but not installed; another hook happened to run the checks, concealing the gap. In a separate incident, an alert was marked resolved while its underlying check still failed. These failures distinguish configuration from execution, detection from acknowledgment, and acknowledgment from verified repair. Evidence should identify the revision examined and remain visible until the condition is resolved or an engineer explicitly accepts the exception.

### Make Recovery Improve Later Work {#make-recovery-improve-later-work}

<!-- index-def: runbook -->

<!-- index-def: deterministic-vs-judgment-split -->

A recovery runbook can separate three kinds of step: execute a mechanically determined operation, delegate bounded judgment with its relevant state and criteria, or escalate a decision requiring human authority. Prepare inputs mechanically where possible, preserve the rationale for a judgment, and record the resulting actions and evidence. This makes the procedure easier to replay and check without pretending that every decision is deterministic.

Recovery can reveal a missing model, an implicit requirement, or a control that fails to act. The engineering question is whether the same problem is likely to recur and what subsequent work should inherit from its repair. DocAble’s completed-phase gate addresses duplicate dispatch by refusing a new assignment when its resolved phase record says the work is complete. Further work requires explicit reopening or an authorized override; an unresolved phase does not trigger this particular refusal ([ref:chapter:appendix-a-governed-delegation]).

Not every incident warrants a permanent mechanism. A rare, inexpensive failure may be better handled through an operating procedure, while repeated reconstruction or consequential failures may justify a model or control. The cost includes maintaining that machinery and resolving its interactions with existing controls. Retire superseded procedures when their replacements are established; otherwise, each repair adds another requirement for later work.
