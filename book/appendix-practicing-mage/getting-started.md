<!-- GENERATED from book/latex/sources/appendix-practicing-mage/getting-started.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

Begin with a bounded engineering problem rather than an organization-wide commitment to agentic development. Choose work whose structure, behavior, and acceptance requirements are sufficiently understood to be represented and checked. The initial objective is to make enough engineering knowledge explicit that an agent can undertake the work and an engineer can evaluate its result.

Structural models are often a useful starting point. Components, dependencies, interfaces, and ownership boundaries may already be recoverable from source code, configuration, and documentation. Begin with a few consequential relationships rather than attempting to describe the entire system. Distinguish the structure that exists from the structure you intend: recovering a dependency does not establish that it belongs there.

Before constructing new machinery, examine what engineers repeatedly reconstruct, which decisions recur, and what must remain true as the implementation changes. Existing schemas, permissions, tests, and review procedures may already enforce some requirements adequately. Additional models and controls are justified when they reduce repeated work, expose missing relationships, or protect properties that existing mechanisms do not reliably preserve. Leave implementation choices open where they do not affect those requirements.

### Choose the Engineering Activity {#choose-the-engineering-activity}

MAGE need not begin with coding agents. During requirements development, models can record stakeholder needs, conflicting constraints, and acceptance criteria. During design, they can expose architectural dependencies, resource limits, and failure scenarios. During implementation, checks on code and configuration can evaluate selected requirements. During operation, deployment models and measurements help determine whether the system continues to satisfy its requirements.

Choose the activity where missing or unreliable engineering knowledge creates the greatest recurring cost. Models can connect decisions across activities without requiring one comprehensive representation or a common agent workflow.

### Choose a Modeling Approach {#choose-a-modeling-approach}

Before accumulating models, establish how they will be interpreted and maintained. [ref:3.2-constructing-and-using-engineering-models:heading:semantic-commitment-and-analysis] distinguishes semantic commitment from the means of storing and interacting with a model. Decide which questions and analyses the representation must support, then choose how engineers and agents will edit, query, visualize, and check it. [ref:practicing-modeling-approaches] offers starting points for those decisions.

<!-- label: practicing-modeling-approaches -->
<!-- table: *Modeling semantics and tooling serve different purposes.* These approaches can be combined; the rows are not a ranking of precision or value. Choose the combination whose analyses and uses justify its construction and upkeep. [short: Choosing modeling approaches and tools] -->
| **Approach and examples** | **Semantic capability** | **Tooling role and practical use** |
|---|---|---|
| Informal models: sketches, ADRs, Markdown | Meaning is stated in prose and conventions, with interpretation left to readers. | Explore alternatives and record qualitative decisions before committing to a machine-interpretable form. |
| UML; PlantUML or Mermaid views [cite: omg2017uml;plantumlDocumentation;mermaidDocumentation] | UML defines standard modeling constructs; a diagram renderer does not establish the semantics of every depicted relation. | Render architecture, behavior, or interaction views; generate them from authoritative models where practical. |
| Project models: typed registries, JSON Schema, OpenAPI [cite: jsonSchemaDocumentation;openapi2026spec] | Schemas define data constraints; OpenAPI describes HTTP interfaces. Project declarations need explicit meanings for their relationships. | Keep models in ordinary project files; validate declarations and build the queries or derived views the work needs. |
| Clafer [cite: claferDocumentation] | Declarative structural and feature models with constraints. | Generate instances, check consistency, and complete configurations. |
| BESSER [cite: besserDocumentation] | A modeling framework with supported model families and transformations. | Create models visually, through textual imports, or in Python; generate code for supported targets. |
| SysML v2 / KerML [cite: omg2025sysml;omg2025kerml] | Defined semantics for system modeling and its kernel constructs. | Connect interacting system views; select tools for the required editing, visualization, and analysis. |
| TLA+ and Alloy [cite: lamport2002;tlaToolboxDocumentation;alloy6Documentation] | Formal behavioral specifications or relational and temporal models. | Use TLC or Alloy analysis under stated scopes and assumptions; TLAPS separately supports proofs. |

Choose the least elaborate approach that supports the questions and analyses you need. Agree on model-element meanings, authoritative sources, and change conventions. A rendering tool such as Mermaid can display a dependency graph, but the project must still define what its edges mean; generating that view from a maintained model can avoid a second account to reconcile. Agents can help construct models, generate views, and migrate representations when those conventions and checks are stable.

Some modeling approaches support formal verification. Such analyses can establish that a model or implementation satisfies specified properties, subject to their assumptions and scope. They do not establish that the specified properties adequately express the requirements. Agents may help construct specifications and proofs, but the engineer remains responsible for the properties being proved and their correspondence with the system. [ref:4.1-from-engineering-models-to-enforcement:heading:independent-obligations-and-evidence] develops this distinction.

The choice of modeling approach is also an economic decision. More explicit semantics can reduce the effort agents spend interpreting models, recovering missing relationships, and checking implementations against engineering requirements. In the terms of the cost-per-correct-admitted-change equation in [ref:7.1-toward-a-theory-of-mage:heading:cost-and-failure-separately], these savings must be weighed against the cost of constructing, validating, and maintaining the models and their tooling. Greater precision is worthwhile when its benefits across subsequent engineering work exceed those costs. It is not an objective in itself.

### Establish the Delegation Boundary {#establish-the-delegation-boundary}

Distinguish choices that follow mechanically from a model from choices that require judgment. Generate a mechanically determined result where a suitable generator exists. When several implementations satisfy the requirements, delegate the choice among them. When experience reveals a recurring decision that later work will face again, consider preserving it in a model, procedure, or control rather than reconstructing it each time.

A structured work order can preserve the intent governing one change: the requested behavior, relevant constraints, acceptance criteria, and links to longer-lived system models. It need not duplicate those models. Nor must a completed work order remain synchronized with the evolving product; it records the intent and evidence associated with a particular engineering decision. Current architectural models make different claims and require maintenance as the system changes.

An ordinary ticket can supply this initial representation. Separate the desired outcome from required properties, permitted scope, acceptance evidence, and unresolved questions. For example, a heading-detection ticket might request recognition of nested headings, require preservation of text and reading order, authorize changes to the detector, and require representative document comparisons. If the expected hierarchy of ambiguous headings is unsettled, record that question for investigation rather than treating any hierarchy as acceptable. A formal requirements registry is unnecessary for this first step.

For the first trial, state what the agent may change, what evidence will support acceptance, and what should stop the work. Separate the producing agent’s completion report from the evidence used to evaluate it. Existing tests, analyses, measurements, and review procedures may already provide much of that evidence. When they do not settle a consequential question, name the remaining judgment and who must exercise it. Keep an escalation path for a mistaken premise, an unavailable dependency, or a requirement the environment cannot adequately evaluate.

Run a small number of comparable work units and retain the interventions they required. Distinguish time spent creating new intent from time spent reconstructing known facts, checking routine conditions, or recovering from a recurring failure. These observations tell you what the next investment should address. A repeated escalation can indicate an appropriate human judgment boundary; it does not automatically justify a new evaluator or permission.

Suppose you leave several agents working and return the next morning. What needs your attention? Some work may be ready for review, some blocked by a dependency, and some waiting for a decision only you can make. You also need to know what has not been done. A useful work record connects each request to its current state and, when completion is claimed, to the evidence offered for acceptance. Comparing those records with the original requests makes omissions visible without requiring you to remember every instruction.

Once you can describe the information you need and the decisions it should support, a small addition to the project’s tooling may be enough to provide it. Agents can help construct a view that gathers work awaiting review, exposes unresolved requests, or connects a completion claim to its checks. This is part of building the software factory described in {{chapter:software-factories}}: the machinery through which you direct and evaluate work can evolve alongside the product. Begin with the question you repeatedly struggle to answer, then consider what would let you answer it reliably.

### From Local Practice to Shared Engineering Infrastructure {#from-local-practice-to-shared-engineering-infrastructure}

MAGE can begin with a model of one component, a behavioral specification for one feature, or a gate protecting one requirement. Broader adoption requires shared conventions, stable identities, and agreement about which engineering decisions the environment should preserve. Those arrangements impose coordination and maintenance costs but allow independently produced changes to reuse the same engineering knowledge.

The tradeoff resembles conventional standardization around programming languages, build systems, and repository conventions. A monorepo with common ownership rules constrains individual teams but can simplify cross-component changes. Shared engineering models and controls serve a similar purpose: they reduce the need to reconstruct architectural decisions or negotiate integration requirements for each change.

The appropriate scale depends on expected reuse. A small project may need only local models and checks; a large organization may justify common infrastructure across many teams. Standardization can also become a constraint when the conventions no longer fit. Expand the environment when the benefits of coordination and reuse justify its carrying cost.

### Expand Delegation Deliberately {#decide-whether-to-expand}

Expand delegated work when the evidence supports increasing its scope or authority. Before doing so, establish that engineers can inspect accepted results, diagnose failures, and continue essential work when the preferred agent or service is unavailable. Evaluate each engineering surface separately: success with one workflow does not establish that other requirements are adequately represented or governed.

An initial success need not be dramatic. It may be enough that an engineer no longer has to reconstruct a dependency, repeat a routine review decision, or remember an acceptance condition.
