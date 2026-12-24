<!-- GENERATED from book/latex/sources/appendix-practicing-mage/measuring-mage.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

MAGE aims to increase the reliable engineering work accomplished with a given investment of human effort and supporting machinery. The cost-per-correct-admitted-change equation in [ref:7.2-toward-a-theory-of-mage:heading:cost-and-failure-separately] develops this economic account; [ref:chapter:6.3-evaluating-docable] examines DocAble’s costs and outcomes. The practical question is whether introducing models and controls improves those outcomes enough to justify construction and maintenance.

### Metrics for Engineering Performance {#metrics-for-engineering-performance}

[ref:practicing-primary-readings] identifies five useful metrics. They measure different properties and should not be combined into a maturity score. Higher throughput does not compensate for unacceptable defects, and additional model coverage is useful only when it supports consequential engineering questions. Model quality and return on engineering capital may require several indicators or case-based assessments; report their basis rather than implying a single numerical measure.

Before changing the engineering environment, establish a baseline using comparable work units, acceptance criteria, completion evidence, human interventions, and subsequent repairs. Use consistent observation windows and distinguish landed changes, completed work orders, and released capabilities. Record changes in workload complexity and consequence rather than attributing every difference to MAGE. Before-and-after comparisons can suggest whether an investment helps, but do not by themselves establish causation.

<!-- label: practicing-primary-readings -->
<!-- table: *Metrics for evaluating MAGE.* The metrics connect engineering outcomes to the book’s account of Modeling, Alignment, and engineering capital. They measure different properties and should be interpreted together rather than combined into a single score. [short: Metrics for evaluating MAGE] -->
| **Metric** | **Measurement** | **Engineering significance** |
|---|---|---|
| Durable throughput | Accepted work units per unit time, distinguishing work that survives a defined observation period from work requiring subsequent repair or rollback. | Measures cumulative progress rather than implementation activity. |
| Defect escape rate | Violations discovered after the enforcement boundary intended to prevent them, relative to relevant accepted work. | Evaluates whether Alignment mechanisms prevent unacceptable work from proceeding. |
| Human engineering effort | Human time spent specifying, reviewing, investigating, correcting, and supervising work, relative to durable output. | Measures how much scarce human effort delegated implementation continues to require. |
| Model quality and coverage | Coverage of selected engineering questions and requirements; correspondence failures, unresolved drift, and validation results. | Evaluates whether models provide trustworthy representations of consequential system properties. |
| Return on engineering capital | Subsequent engineering effort or losses avoided through reusable models and controls, compared with their construction and maintenance costs. | Evaluates whether governance conversion produces lasting economic value. |

### Relationship to Established Engineering Metrics {#relationship-to-established-engineering-metrics}

Established engineering metrics remain useful. DORA measures delivery performance [cite: dora-metrics], structural metrics describe implementation relationships [cite: chidamber1994metrics], and testing metrics report selected evidence about quality. [ref:practicing-established-metrics] shows how these measurements can be interpreted alongside MAGE’s questions about model adequacy, enforcement, human effort, and the costs of maintaining engineering machinery.

The distinction is between observing an outcome and explaining whether the engineering environment contributes to it. A dependency count does not establish whether the dependencies are intended; test coverage does not establish that the required properties are checked. Models and controls can supply those additional relationships, provided their own correspondence and effectiveness are evaluated.

<!-- label: practicing-established-metrics -->
<!-- table: *MAGE measurements complement established engineering metrics.* Existing measures describe delivery, quality, productivity, and operational performance. MAGE adds questions about engineering models, enforcement, human effort, and the continuing value of engineering infrastructure. [short: Relationship to established engineering metrics] -->
| **Established metrics** | **What they measure** | **Additional questions for MAGE** |
|---|---|---|
| DORA delivery metrics | Deployment frequency, change lead time, change fail rate, failed deployment recovery time, and deployment rework rate. | Is delivery producing durable, acceptable work? What human effort and governance costs does it require? |
| Code quality and structural metrics | Coupling, complexity, dependency violations, and change propagation. | Does the implementation conform to intended architecture? Are consequential relationships represented and checked? |
| Testing and defect metrics | Test coverage, mutation scores, escaped defects, and regression frequency. | Which engineering requirements are checked? Do findings prevent unacceptable changes from being admitted? |
| Developer productivity metrics | Cycle time, review time, throughput, and developer experience [cite: forsgren2021space]. | How much human engineering effort is required per durable result? Which investments reduce repeated work? |
| Operational reliability metrics | Availability, incidents, recovery time, and error-budget consumption. | Did missing models or ineffective controls contribute to failures? Did the relevant operational mechanisms execute? |

### Evaluating Outcomes and Costs {#evaluating-outcomes-and-costs}

**Durable throughput.** Track reopenings, rollbacks, and repeated repairs within the observation window. Report recently accepted work whose durability is not yet observable separately from work that has survived the window. A later requirements change does not necessarily invalidate the original result; repeated repairs needed to satisfy the original requirement do. Commit counts and immediate ticket closure omit this distinction.

**Defect escape rate.** Record the violated requirement, intended enforcement boundary, affected revision, and discovery. A failed test before admission demonstrates detection; the same defect found after that boundary demonstrates an escape. For a work-unit escape rate, divide accepted units with an escape by relevant accepted units in the same cohort and observation window; report defect counts separately. Compare rates only when requirements and opportunities for observation are sufficiently comparable. More reports may reflect better observation, and no reports may reflect weak observation.

Keep failures of the requirements or specification distinguishable from escapes through an intended enforcement boundary. A system may faithfully satisfy its recorded requirements and still fail its intended use. Record that as evidence about what was required, rather than silently treating it as a failed implementation or excluding it from product-quality review.

**Human engineering effort.** Record specification, repeated reconstruction, review, exception handling, recovery, and consequential judgment, using time where practical and intervention records otherwise. Relate effort to durable output. Keep intentional engineering decisions visible: choosing a requirement or interpreting ambiguous evidence differs from explaining the same convention again. Effort has been saved when work becomes unnecessary or the environment performs it reliably, not merely when it stops being recorded.

**Return on engineering capital.** Retain concrete examples of later benefit: a dependency no longer reconstructed, a recurring failure prevented, a larger task made tractable, or knowledge retained after its original author has left. Account for construction, execution, understanding, reconciliation, and maintenance over a declared period. A model may repay its cost without preventing a defect; a control may justify itself through a consequential risk rather than frequent use. Reuse counts alone establish neither return. A temporary increase in effort or decrease in throughput may fund later capability; evaluate that investment across subsequent work, not only its first use.

As in other forms of engineering, we seek to accomplish worthwhile work economically over the life of the system, rather than minimize the cost of each undertaking in isolation. When deciding where to spend the next increment of engineering effort, consider not only what it will deliver immediately but also what engineering capital it will leave behind. A more capable agent may accomplish the current task cheaply, while an investment in a reusable model or evaluation mechanism may make many subsequent tasks cheaper or easier to govern. The appropriate comparison includes the expected future benefits and carrying costs of that machinery, subject to the requirements the engineering effort must satisfy.

### Evaluating the Engineering Environment {#evaluating-the-engineering-environment}

**Model quality and coverage** depend on the claims each model makes. A descriptive model must correspond to its subject; a prescriptive model must express the desired properties accurately. Where a prescription is authoritative, assess implementation conformance separately: disagreement may identify work still required to satisfy its requirements. A derived view also depends on its source and transformation. Historical work records describe the intent and evidence associated with a past change; models describing the current architecture must remain consistent with the system they describe. Examine drift findings, failed queries, missing consequential coverage, and reconciliation evidence. Freshness means correspondence after relevant change, not a recent edit date or valid link. [ref:3.6-system-knowledge:heading:maintaining-correspondence] develops these maintenance requirements.

Include requirements-facing coverage in this review: which requirements have relevant models and evidence, which controls retain a justification, and which relationships are unresolved or stale? Sample the meaning of the links as well as their existence. A complete set of references can connect inadequate artifacts, so a traceability count is not a model-quality score. The sample metrics in [ref:7.5-research-agenda:heading:research-measuring-engineering-progress] provide candidate ways to measure coverage, traceability integrity, evidence availability, and governance effectiveness.

Correspondence alone does not establish that the model expresses the right requirement, as [ref:4.1-from-engineering-models-to-enforcement:heading:independent-obligations-and-evidence] explains. Check the machinery as well: a validator may inspect the wrong artifact, or a gate may fail to act on a finding. These failures undermine both acceptance and the metrics used to evaluate it. Identify who or what consumes each representation and which decision it supports. Where enforcement is intended, introduce a representative violation and check both its detection and the resulting admission decision. A successful execution of the check alone does not establish either.

Include the health of observation in the review. Did scheduled checks run? Which revisions did they inspect? Could a check fail without anyone seeing or acting on its result? Were exceptions closed through verified repair or only acknowledgment? An empty findings list is uninterpretable when the check never ran. Similarly, an uncalibrated visual indicator is status, not a quantitative measurement. Preserve enough of the observation process to distinguish a quiet system from a silent sensor.

### Diagnosing Changes in Performance {#diagnosing-changes-in-performance}

Changes in engineering outcomes should prompt investigation of both the work and the machinery supporting it. Declining throughput may reflect validation latency, queueing, or increased human intervention; escaped defects may reveal missing requirements or ineffective controls. Before adding machinery, use [ref:stalled-work-diagnosis] to distinguish what limits the work.

<!-- label: stalled-work-diagnosis -->
<!-- table: *Diagnosing stalled work.* Four possible limits on engineering work and the changes each calls for. [short: Diagnosing stalled work] -->
| Limit | The question | If that is the gap |
|---|---|---|
| Searcher | Can the available intelligence find a good candidate? | Change the foundation model, tools, decomposition, or search strategy. |
| Model | Is consequential structure missing from the representation? | Make it explicit. |
| Oracle | Can the environment tell good candidates from bad? | Strengthen the evidence, validation, or simulation. |
| Target | Do we know what "good" even means? | Stop building and learn. |

A stronger reasoner does not settle an unknown requirement; another validator does not supply a missing abstraction; more modeling cannot answer a product question whose answer must come from users or deployment. Additional controls and a larger support codebase do not necessarily indicate improvement; their costs and interactions must be considered.

Review these relationships at a cadence appropriate to the work and after consequential incidents. Where evidence identifies a recurring failure or repeated engineering effort, a model or control may be justified. Where machinery no longer contributes sufficient value, revise or retire it. Subsequent measurements should establish whether the change improves engineering outcomes rather than merely increasing the amount of governance.
