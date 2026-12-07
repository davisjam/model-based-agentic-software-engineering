---
title: Act II — Delegation and Control
week:
mage_readings: []
objectives: []
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: draft
---


# Act II — Delegation and Control

*How do we delegate realization, preserve what matters, govern what is produced, and learn when reality contradicts our expectations?*

Act II turns from the structures used to reason about software to the work of realizing systems, and to the problem of retaining control over that work when an engineer does not perform it personally. We begin with capable software agents and the familiar engineering problem of delegation: bounding work, equipping a delegate, granting authority, and obtaining evidence about the result.

The rest of the Act examines two questions about delegated realization: have we adequately expressed what we intend to build, and does the resulting artifact fulfill those obligations? Let *E* denote adequate encoding of the intent in a representation *R*, and *F* fulfillment of the encoded obligations. Chapter 7 calls their joint occurrence **faithful production**:

> **p<sub>R</sub> = P(E ∩ F | R) = P(E | R) · P(F | E, R)**

The first term concerns what we ask for; the second concerns whether the production process fulfills an adequate encoding. Interpretation remains part of realization: an agent can misunderstand a representation, plan badly, implement incorrectly, or fail to correct a defect. Grouping these activities in the second term does not assume that they succeed separately or independently. The task, foundation model, harness, and engineering environment provide the conditions under which the probabilities are considered. {mage:7.1} develops the account and distinguishes faithful production from other ways of obtaining an acceptable result.

Act II uses this decomposition to organize four engineering problems, followed by a practical synthesis:

| Unit | Engineering problem |
|---|---|
| **Delegation** | Design the work, capability, authority, and evidence around delegated realization |
| **Modeling** | Represent consequential knowledge so that it can be encoded and interpreted while leaving irrelevant realization choices free |
| **Alignment** | Give selected obligations authority independent of whether the producing reasoner gets them right |
| **Failure-Aware Engineering** | Use failures as evidence about what the engineering environment should change |
| **Building Software with Agents** | Put delegation into practice with context, tools, skills, feedback, and the engineered production system around agents |

The progression is deliberate. Delegation defines the realization problem. Modeling improves the conditions under which realization occurs. Alignment governs selected consequences when realization is unacceptable. Failure-Aware Engineering uses the resulting evidence to change the models, controls, or assumptions that future work inherits.

Act II concludes by putting these ideas into practice. A coding agent requires task-relevant context, tools, project instructions, reusable procedures, and evidence about the work it performs. These mechanisms can accumulate into a software factory: a production system that organizes how changes are made and establishes which resulting changes are acceptable. The factory connects the individual decisions of delegation to a continuing organizational capability.

The decomposition helps locate an engineering problem without promising that its probabilities are easy to measure. Improving realization does not by itself repair an omitted obligation. Conversely, a clear representation does not ensure that an implementation fulfills it. Students use these distinctions to decide whether to revise their engineering intent, its representation, or the machinery used to realize and evaluate it.

- **[Delegating to Software Agents: Old Problem, New Properties](01-delegation/index.md)** — how contemporary agentic systems work, and how to bound, equip, authorize, and verify delegated realization.
- **[Modeling: Purposeful Reduction · Degrees of Semantic Commitment](02-modeling/index.md)** (2 lectures) — how engineering knowledge is represented; what a representation must preserve; how models constrain realization without determining it; and how implementations and models correspond.
- **[Alignment: From Guidance to Authority](03-alignment/index.md)** — how selected obligations acquire authority beyond the producing reasoner's judgment, and how realizations are admitted, rejected, or constrained.
- **[Failure-Aware Engineering](04-failure-aware-engineering/index.md)** — what to learn when reality contradicts expectation, and how that evidence changes models, controls, the engineering environment, and the engineer.
- **[Building Software with Agents](05-building-with-agents/index.md)** (3 lectures) — practical agent harnesses, project instructions, MCP, skills, and feedback loops; then process design, tolerance, and agentic software factories.

Act III applies these engineering methods to the technical concerns of software systems: execution environments, data, architecture, dependencies, performance, reliability, security, and operation.
