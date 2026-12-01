---
title: "Course in Review: Engineering Controlled Change"
readings:
  groups:
    - heading: Where engineering work moves
      items:
        - cite: davis2026mage
          locator: 'chap. 6, §6.1 A Theory of MAGE and §6.2 What the Theory Predicts'
          annotation: '{mage:6.1} and {mage:6.2} Davis, 2026. The economic argument underneath the lecture''s treatment of engineering capital and of the changing profession: governance conversion, and why a change inherits the architecture, representations, conventions, obligations and tests that earlier work produced. §6.2 is the more useful of the two here, because it treats engineering capital as a quantity that can fail to materialize, and gives the conditions under which a conversion does not pay.'
        - cite: davis2026mage
          locator: 'chap. 7, §7.1 The Reorganization of Software Work'
          annotation: '{mage:7.1} Davis, 2026. The chapter argues that commodity intelligence changes software engineering''s cost structure rather than invalidating it: when implementation consumes less of the engineering budget, the relative value of specification, architecture, modeling, validation, measurement and governance rises. Read it for the distinction the lecture turns on, between accelerating the coding portion of the work and reorganizing the whole production process. Ask yourself which of your own project''s activities got cheaper this semester, and which got more consequential as a result.'
    - heading: What the engineer still owes
      items:
        - cite: beyer2016sre
          locator: 'chapter 15, Postmortem Culture: Learning from Failure'
          annotation: 'Beyer, Jones, Petoff and Murphy (eds.), *Site Reliability Engineering* (O''Reilly, 2016), [chapter 15](https://sre.google/sre-book/postmortem-culture/). Carried over from Operations & SRE. Reread the section on corrective actions against this unit''s closing questions: it is the clearest short account of the difference between repairing one failure and changing the conditions that let its class recur.'
        - cite: davis2026mage
          locator: 'chap. 7, §7.4 The Engineer and §7.5 What Cannot Be Delegated?'
          annotation: '{mage:7.4} and {mage:7.5} Davis, 2026. These two sections pose the question the final lecture closes on: if agents can implement changes, maintain models, run analyses and propose engineering moves, what remains the engineer''s work? The answer offered is not a list of tasks machines currently perform badly, because such lists expire. It is informed control and responsibility for what the system should mean. Read §7.5 last; it is the book''s coda and it states where the difficulty moves rather than claiming the difficulty disappears.'
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: draft
materials:
  - title: "Lecture slides — Course in Review: Engineering Controlled Change"
    src: 3-7-Engineering-Controlled-Change.pptx
---

**Premise.** *Software engineering is the exercise of informed control over software systems and the acceptance of responsibility for their outcomes; what changes is the means by which engineers do it.*

This course began by asking what distinguishes software engineering from programming. We then studied the activities through which engineers establish what software should accomplish, determine how it should work, and obtain evidence that it satisfies its obligations. We examined how those activities can be delegated to agents, and how the same engineering method applies to the technical concerns of a deployed system.

This final unit brings those subjects together. We revisit the software development life cycle, make the common method of Act III explicit, and consider how the profession is changing. We close on the directions your own career might take.

## Structure of this unit

One lecture: a retrospective on the three acts, followed by discussions of the nature and future of software engineering, professional responsibility, career directions, and opportunities for further study. Throughout, we draw on what you learned building the semester project.

## The objects of our discipline

Three definitions have been in force since week one, reproduced here in the wording you first met.

> **Software.** Software is an expressive medium in which behavior is represented for execution by machines, including through both conventional instruction-based computation and machine reasoning.

> **Software engineering.** Software engineering is the engineering discipline of controlled change in software systems. It creates and evolves software while preserving sufficient control over the properties and consequences that matter.

> **Engineering.** Engineering is the discipline of exercising informed control over consequential systems and accepting responsibility for their outcomes. Engineers need not personally perform every act required to realize a system. They must retain sufficient command to understand and direct it, evaluate the evidence for its consequential properties, recognize when its assumptions fail, and intervene when necessary. They remain answerable for the consequential decisions made under their authority.

Read in order, they name the medium we work in, the engineering activity associated with that medium, and the characteristics that make an activity engineering at all. Nothing in the third definition requires the engineer to write the code.

Programming is one important means of realizing software. Software engineering covers the decisions about what should be realized, how it should be organized, which properties it must preserve, and what evidence justifies its use. The two activities are related and distinct.

*How would you explain that difference to someone entering the course today, and has your answer changed since August?*

## Act I: Foundations

Act I examined the activities of the software development life cycle in terms of the engineering problems they address and the decisions they support.

![Eight life cycle activities, each paired with the engineering question it answers, with three feedback returns that differ in how far back they reach.](figures/sdlc.svg)

Software processes arrange these activities differently. A process may establish distinct phases, interleave activities within short iterations, or undertake them continuously. The engineering problems remain whichever arrangement is chosen, which is why the figure shows feedback rather than a sequence of gates.

Act I also examined metrics, modeling, and engineering judgment. Measurements and models support decisions throughout the life cycle. The engineer determines which properties matter, which representations are appropriate, and what evidence is sufficient given the consequences of the decision.

Consider how your team organized its work this semester. Many teams spend the early weeks implementing, then find that requirements, architectural decisions, integration, or validation needed more attention than they had planned for.

*If you began the semester project again tomorrow, what would you do differently in its first two weeks?*

## Act II: Engineering with Agents

Act II examined how the availability of agents changes the organization of engineering work. Delegation is familiar in engineering: engineers rely on other people, suppliers, tools, and automatic machinery to realize their intentions. Agents widen the range of activities that can be delegated.

Three subjects carried the act.

- **Agents and delegation.** The engineer establishes the objectives, context, constraints, and authority under which an agent operates. Delegation may cover investigation, design, implementation, and evaluation. The engineer determines which decisions require oversight and what evidence is needed to judge the resulting work.
- **Modeling.** Models represent selected engineering knowledge in forms that people, agents, and other tools can use. They establish obligations while preserving freedom in realization. The engineer judges which properties warrant explicit representation and how much precision is appropriate.
- **Alignment and governance.** Active alignment brings a system into correspondence with a model; passive alignment preserves established properties across later changes. A governed engineering environment carries mechanisms that enforce selected obligations, which reduces how much depends on a person or an agent remembering them.

![The engineer delegates work into an engineering environment where an agent may perform any of five activities, and evidence returns for decision.](figures/delegated-engineering.svg)

These ideas reach past implementation. An agent may construct an architectural model, propose alternative designs, build validation mechanisms, or investigate an operational failure. The engineer's responsibility concerns the adequacy of the delegated work and the conditions under which its results are accepted.

Your semester project gave you room to experiment with these arrangements. Some delegated activities worked immediately. Others required better specifications, models, instructions, tools, or validation mechanisms before they did.

*Which activities did you learn to delegate well, and what changes to your engineering environment made that delegation possible?*

## Act III: Engineering Software Systems

Act III examined the technical concerns that arrive when a useful program becomes a software system. The subjects differed considerably, and every unit followed the same engineering method.

![Six stages from understanding a problem to evaluating a result, bracketed by Pólya's phases, with three returns named by what the evaluation found.](figures/common-engineering-method.svg)

Pólya's account of problem solving brackets the stages: understand the problem, devise a plan, carry out the plan, and look back. Our treatment emphasized the part models play in devising a solution, the judgment involved in choosing among alternatives, and the evidence needed to evaluate the result.

The method appeared in each unit over a different subject.

| Unit | Problem | Representative models | Engineering decisions | Evidence |
| --- | --- | --- | --- | --- |
| Compute Environments & Deployment | Establish an execution environment and introduce changes into it | Deployment topology, release pipeline | Placement, isolation, deployment strategy | Deployment and recovery checks |
| Data Management | Represent and preserve information | Schemas, invariants, transaction models | Storage, consistency, coordination | Constraint and transaction tests |
| Technical Debt, Architecture & Dependencies | Maintain understanding and manage the cost of change | Dependency graphs, cost models | Retain, restructure, replace | Change-impact and compatibility evidence |
| Performance & Reliability | Satisfy obligations under load and under failure | Queueing models, FMEA, fault trees | Capacity, optimization, containment, recovery | Measurements and failure testing |
| Security Engineering | Protect consequential assets and behavior | Threat models, trust boundaries | Security mechanisms and mitigations | Security analyses and tests |
| Operations & SRE | Maintain acceptable service | Objectives, error budgets, runbooks | Operational policies and interventions | Telemetry and incident evidence |

Each unit introduced technical knowledge and a repertoire of mechanisms. The engineer's task was to determine which mechanisms suited a particular system. A database transaction, a container, a circuit breaker, and a deployment gate solve different problems, and choosing any of them requires understanding its guarantees, assumptions, costs, and limitations.

## One system, many models

Throughout Act III we examined the same campus room reservation service from different perspectives. Its deployment topology, data model, dependency model, workload and failure model, threat model, and operational objectives describe different properties of one system.

![Six engineering models, each describing selected properties of one reservation service, every connection carrying the same relationship.](figures/models-of-one-system.svg)

Consider a new requirement: students may reserve a room for a recurring weekly meeting. It looks like a change to application behavior, and it reaches five models.

- **Data.** How is a recurrence represented, and can the no-overlap invariant still be enforced where it was enforced before?
- **Architecture.** Which component owns recurrence rules, and which owns conflict detection?
- **Performance.** What additional work does conflict-checking a series demand, and at what point in the request path?
- **Security.** Who may create, modify, or cancel a series, as distinct from one of its occurrences?
- **Operations.** How would an operator detect a series that was accepted when it should have been refused?

Not every change requires revisiting every model. The engineer identifies the consequential properties of the proposed change and determines which analyses and which evidence are warranted. That triage is the work, not a step that precedes it.

Models must also stay sufficiently consistent with one another and with the system they describe. A deployment model that omits a newly introduced service can invalidate a failure analysis. A changed data representation can invalidate an assumption in an authorization model. A stale model is worse than a missing one, because it still answers.

*Suppose the semester project were deployed across ten organizations rather than one. Which engineering concerns would become more important, and which models would you build or revise?*

## Engineering controlled change

The three acts examined complementary aspects of one discipline.

| Act | Contribution |
| --- | --- |
| I. Foundations | Establishes the activities and decisions through which software is engineered |
| II. Engineering with Agents | Examines how those activities can be delegated and governed |
| III. Engineering Software Systems | Applies the engineering method to consequential technical properties |

These activities recur for as long as a system lives. An incident exposes a missing requirement. A performance measurement forces an architectural change. An implementation experiment shows that a simpler design is feasible.

![A proposed change passes through five engineering activities, any of which may be delegated, inside a boundary of authority that is not.](figures/engineering-controlled-change.svg)

Engineering also produces capabilities that later work reuses. Specifications preserve knowledge about obligations. Architectural models make change-impact analysis cheap. Regression tests detect the recurrence of selected failures. Deployment gates carry a release policy across every future release. Runbooks preserve operational knowledge.

These artifacts and mechanisms become engineering capital when their continuing value exceeds the cost of building and maintaining them. None of it is free: models drift, tests go obsolete, and controls interfere with one another. An organization can invest in its capacity to engineer software as well as in the software itself.

*What has your team accumulated this semester that would make the next change easier or safer than the last one?*

## The changing profession

Software engineering has been reorganized before, each time by something that made one activity cheap. Compilers removed the need to write machine instructions. Libraries and frameworks made existing implementations reusable. Cloud platforms made sophisticated execution environments available without requiring every organization to build its own infrastructure.

Agents take part in a broader range of engineering activities: interpreting requirements, proposing designs, implementing changes, building tests, and investigating failures. Their availability changes both the cost of individual activities and the ways those activities can be organized.

As implementation becomes less expensive, organizations may find that other activities limit their engineering capacity. They may invest more heavily in requirements, architecture, validation, integration, or operational control. Agents may then reduce the cost of those activities too, producing further change in how engineering work is arranged.

Several directions are plausible. Some organizations will keep familiar development processes while using more capable tools. Others will adopt more extensive model-based engineering, or build agentic software factories. In some domains, inexpensive implementation may make short-lived, highly customized software economically attractive. These directions are not mutually exclusive: the arrangements that suit a disposable application differ considerably from those that suit financial infrastructure or medical software.

*Is an engineer who delegates nearly all implementation still doing software engineering? What if that engineer also delegates design, modeling, and validation? What must remain under informed control?*

Distinguish the capability to perform an activity, the authority to make a decision, and the responsibility for its consequences. Those distinctions will remain useful as the capabilities of our tools change.

## Careers in software engineering

Software engineering covers a wide range of professional activity. Your first position may emphasize implementation, and your responsibilities and technical interests are likely to move over the course of a career.

### Technical and managerial directions

Many engineering organizations distinguish a technical path from a managerial one.

![A shared early trunk forks into a technical and a management ladder of equal height, joined by a lateral move between the two paths.](figures/engineering-career-paths.svg)

On the technical path, engineers progress through senior, staff, principal, and distinguished positions. Responsibilities expand from individual components to architectural decisions, cross-system technical problems, engineering practice, and technical leadership.

On the managerial path, engineers become engineering managers, directors, and executives. Responsibilities increasingly concern people, organizational capability, resource allocation, coordination, and engineering strategy.

Both paths require engineering judgment. Technical leadership does not require personally implementing every consequential change, and engineering management requires enough technical understanding to evaluate decisions and organize the work responsibly. Titles and responsibilities vary among organizations, and engineers move between the paths.

### Roles and specializations

The activities studied in this course also correspond to professional specializations.

| Representative role | Engineering emphasis |
| --- | --- |
| Software engineer, application developer | Application behavior, design, realization, validation |
| Systems or embedded software engineer | Execution environments, hardware interaction, resource constraints |
| Software architect | System structure, interfaces, technical strategy |
| Data engineer | Information representation, transformation, storage, integrity |
| Platform or infrastructure engineer | Execution environments, deployment, engineering automation |
| Performance or reliability engineer | Resource behavior, failure analysis, system guarantees |
| Security engineer | Threat modeling, security mechanisms, assurance |
| Site reliability engineer | Observability, operational control, service reliability |
| Verification or quality engineer | Specification, analysis, validation, assurance |
| Research engineer | Investigation and development of new technical capabilities |

These roles overlap. A small organization may expect one engineer to cover many of them; a large one may staff specialized teams. The distinctions are directions for developing expertise rather than rigid professional categories.

## Further study

This course surveyed a broad range of engineering problems. Addressing a particular problem in greater depth requires specialized technical knowledge, and graduate study is one way to develop it.

| Area of advanced study | Connections to this course |
| --- | --- |
| Operating systems | Isolation, scheduling, concurrency, resource management, execution environments |
| Computer networking | Communication, deployment, latency, network failures, security boundaries |
| Distributed systems | Replication, coordination, consistency, fault tolerance |
| Databases | Data models, transactions, query processing, information integrity |
| Programming languages and compilers | Software representations, type systems, static analysis, transformations |
| Formal methods and verification | Precise specifications, invariants, automated reasoning, correctness guarantees |
| Computer security | Adversarial behavior, vulnerability analysis, protection mechanisms |
| Computer architecture | Hardware constraints, performance, embedded and heterogeneous systems |
| Artificial intelligence and machine learning | Agent capabilities, automated reasoning, uncertainty, evaluation |
| Human-computer interaction | User requirements, usability, accessibility, human evaluation |

A master's degree can provide depth in one or more of these areas. Research-oriented graduate study offers the chance to investigate problems for which established engineering methods are inadequate or unavailable.

Specialization complements the broad perspective this course develops. An engineer with deep knowledge of operating systems is better equipped to reason about isolation and resource constraints. An engineer with expertise in formal verification can establish properties for which testing provides insufficient evidence.

*Which engineering problems did you find most interesting this semester, and what additional technical knowledge would help you address them?*

## Closing questions

You are entering a profession whose technologies and organization are changing quickly. The engineering activities studied in this course will keep evolving, as will the knowledge and mechanisms through which engineers perform them.

Bring your semester project, and consider these questions in light of it.

1. How is software engineering different from coding?
2. How has working with agents changed your understanding of engineering?
3. Which activities would you delegate if agents became substantially more capable?
4. What responsibilities would remain yours?
5. How do you expect software engineering to change during your career?
6. What kind of engineer would you like to become?

Answer the fourth question twice. The second time, ask whether you are keeping each task because judgment is genuinely required or because you are used to a person doing it. We close on the definition we began with: engineering is the discipline of exercising informed control over consequential systems and accepting responsibility for their outcomes.
