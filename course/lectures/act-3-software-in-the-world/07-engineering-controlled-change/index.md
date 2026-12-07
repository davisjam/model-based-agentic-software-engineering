---
title: "Course in Review: Engineering Controlled Change"
readings:
  groups:
    - heading: The changing engineering profession
      items:
        - cite: davis2026mage
          locator: 'chap. 8'
          annotation: "This chapter examines how inexpensive implementation changes the organization of engineering work, the role of engineering models, and the responsibilities of the engineer. As you read, consider how your understanding of software engineering has changed during this semester and what capabilities you should continue to develop as you enter the profession."
    - heading: Putting these ideas into practice
      items:
        - cite: davis2026mage
          locator: 'appendix B, "Practicing MAGE"'
          annotation: "This appendix offers practical guidance for introducing, operating, and evaluating model-based agentic engineering practices in new and existing projects. Consider how you would approach your semester project if you were starting it again, and how you might apply these practices in the next engineering organization you join."
    - heading: Industry perspectives on the future of software engineering
      items:
        - cite: orosz2026craft
          annotation: "Orosz draws on contemporary industrial experiences to discuss how engineering organizations are adapting their practices to AI-assisted development and what these changes mean for software engineers and their careers."
        - cite: bender2026tipping
          annotation: "Bender examines the changing software engineering ecosystem from a systems perspective, considering how engineering practices, environments, and professional capabilities must evolve as AI becomes more capable."
      note: "These two talks are also eligible for your reading reflection. They offer independent industry perspectives on how artificial intelligence is changing software engineering. As you watch, compare their observations and recommendations with the principles and practices we have studied this semester."
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: ready
materials:
  - title: "Lecture slides — Course in Review: Engineering Controlled Change"
    src: 3-7-Engineering-Controlled-Change.pptx
---

**Premise.** *Software engineering is the discipline of controlled change in software systems. Engineers exercise informed control over these systems and accept responsibility for their outcomes.*

This course began by asking what distinguishes software engineering from programming. We studied the engineering activities involved in creating and evolving software, how those activities can be delegated, and how engineers address the technical problems of building and operating software systems.

In this final unit, we consider what these subjects collectively tell us about software engineering as a discipline and as a profession.

## Software and engineering

Recall our definitions of software, software engineering, and engineering.

> **Software.** Software is an expressive medium in which behavior is represented for execution by machines, including through both conventional instruction-based computation and machine reasoning.

> **Software engineering.** Software engineering is the engineering discipline of controlled change in software systems. It creates and evolves software while preserving sufficient control over the properties and consequences that matter.

> **Engineering.** Engineering is the discipline of exercising informed control over consequential systems and accepting responsibility for their outcomes. Engineers need not personally perform every act required to realize a system. They must retain sufficient command to understand and direct it, evaluate the evidence for its consequential properties, recognize when its assumptions fail, and intervene when necessary. They remain answerable for the consequential decisions made under their authority.

Software is distinctive among engineering media in the ease with which it can be changed. We therefore often allocate to software the responsibilities we expect to change, such as business rules, regulatory obligations, and user requirements. The ease of modifying software creates a corresponding need to manage its evolution.

Over the life of a software system, knowledge of its original design may dissipate, its architecture may deteriorate, and its obligations may become increasingly difficult to establish. Software engineering seeks to maintain informed control throughout this evolution.

The distinction between engineering and realization is common across engineering disciplines. The engineering of a bridge involves decisions about its structure, materials, loads, and safety, independently of how the concrete is poured. Similarly, the engineering of a software system involves decisions about its behavior, architecture, operating conditions, and acceptable risks, independently of how the code is written.

Engineers may participate directly in realization, and doing so can inform their engineering decisions. The exercise of engineering judgment and the responsibility for those decisions are distinct from the means of realization.

*How would you explain the difference between programming and software engineering to someone entering this course? Has your answer changed since August?*

## Act I: Foundations

Act I examined the software development life cycle. For each activity, we considered the engineering problem it addresses, the decisions engineers must make, and the techniques available to support those decisions.

![Eight life cycle activities, each paired with the engineering question it answers, with three feedback returns that differ in how far back they reach.](figures/sdlc.svg)

Waterfall, iterative development, and continuous delivery organize these activities differently. The underlying engineering problems are common to all three. Feedback from one activity may require us to reconsider decisions made in another.

Throughout the life cycle, engineers use measurements and models to inform their decisions. Engineering judgment is required to determine which properties matter, how to represent them, and what evidence is sufficient.

*If you began the semester project again tomorrow, what would you do differently in its first two weeks?*

In reflecting on your project, distinguish ordinary engineering work from avoidable rework. A specification may appropriately leave decisions to be made during implementation. An ambiguity or inconsistency, by contrast, may require previously completed work to be redone. Implementation may also reveal information that could not reasonably have been obtained earlier. Additional specification is worthwhile when it prevents expensive rework. Other decisions can be deferred until implementation, and some uncertainties are best resolved through experimentation.

## Act II: Engineering with Agents

Delegation is familiar in engineering. Engineers rely on colleagues, suppliers, tools, and machinery to realize their intentions. Agents expand both the range of activities that can be delegated and the number of people in a position to delegate them. Even a junior engineer may now direct several agents in the course of ordinary engineering work.

Delegation, and the judgment required to delegate effectively, are becoming part of every engineer's work.

- **Agents and delegation.** Engineers establish the objectives, context, constraints, and authority under which agents work. They determine which decisions to delegate and what evidence is needed to evaluate the results.
- **Modeling.** Engineering models make knowledge and intent explicit so that people and agents can reason about a system. Engineers specify the obligations that matter while deliberately preserving degrees of freedom.
- **Alignment and governance.** Engineers establish mechanisms that enforce selected obligations. Active alignment establishes desired properties; passive alignment preserves them during subsequent changes.

Engineering models can both communicate intent and support validation. A state machine can guide implementation and provide a basis for checking execution traces. An architectural model can guide the organization of components and provide a basis for analyzing their interactions.

![The engineer delegates work into an engineering environment where an agent may perform any of five activities, and evidence returns for decision.](figures/delegated-engineering.svg)

Engineers can delegate activities throughout the software development life cycle, including requirements analysis, architectural modeling, design exploration, validation, and operational diagnosis. The appropriate degree of delegation depends on the capabilities of the agent, the engineering environment, and the consequences of an error.

*Your semester project gave you an opportunity to experiment with these approaches. Which activities did you learn to delegate effectively, and what changes to your engineering environment made that delegation possible?*

## Act III: Engineering Software Systems

Act III examined the technical problems that arise when we build and operate software systems. Although the subjects ranged from data management to security and reliability, we approached them in a common way: identify the properties that matter, model the system, consider alternative designs, and evaluate the resulting system.

![Six stages from understanding a problem to evaluating a result, with four returns named by what the evaluation found and a bracket marking engineering judgment throughout.](figures/common-engineering-method.svg)

Each unit introduced models, analytical techniques, and mechanisms appropriate to its subject. The choice among them required technical knowledge and engineering judgment. The following table summarizes some of the engineering decisions we studied and the evidence that could inform them.

| Unit | Engineering problem | Representative models | Engineering decisions | Evidence |
| --- | --- | --- | --- | --- |
| Compute Environments & Deployment | Establish execution environments and introduce changes safely | Deployment topology, release pipeline | Placement, isolation, release strategy | Pipeline admission checks, deployment checks, canary observation, rollback |
| Data Management | Represent and preserve information | Schemas, invariants, transaction models | Storage, consistency, coordination | Integrity checks, transaction and concurrency tests |
| Technical Debt, Architecture & Dependencies | Manage the cost and risk of change | Dependency graphs, cost models | Retain, restructure, replace | Dependency analysis, change-impact analysis, compatibility tests |
| Performance & Reliability | Meet resource and service obligations under load and failure | Queueing models, resource models, FMEA, fault trees | Capacity, optimization, containment, recovery | Load tests, profiling, resource measurements, fault injection |
| Security Engineering | Protect assets and system behavior against adversaries | Threat models, trust boundaries | Security mechanisms and mitigations | Static analysis, fuzzing, penetration testing, authorization tests |
| Operations & SRE | Maintain acceptable service in production | Service-level objectives, error budgets, runbooks | Operational policies and interventions | Service-level indicators, traces, incident analysis |

A database transaction, a container, a circuit breaker, and a deployment gate address different engineering problems. Choosing among the available mechanisms requires understanding their guarantees, assumptions, costs, and limitations.

## One system, many models

Throughout Act III we examined the same campus room reservation service from different perspectives. Its deployment topology, data model, dependency model, workload and failure model, threat model, and operational objectives describe different properties of one system.

![Six engineering models, each describing selected properties of one reservation service, every connection carrying the same relationship.](figures/models-of-one-system.svg)

Some engineering questions require information from several models. A security analysis, for example, may draw on the data model to identify sensitive information, the architectural model to determine which components can access it, and the deployment model to establish which interfaces are externally accessible.

Consider a new requirement: students may reserve a room for a recurring weekly meeting. Introducing recurring reservations affects several engineering properties of the system.

- **Data.** How should recurring reservations be represented, and how can the system prevent overlapping reservations?
- **Architecture.** Which component should own recurrence rules, and which should detect conflicts?
- **Performance.** How does the cost of conflict detection grow with the number of occurrences in a series?
- **Security.** Who may create, modify, or cancel a series or an individual occurrence?
- **Deployment.** Does the change require a data migration or a coordinated release?
- **Operations.** What evidence would reveal incorrectly accepted or rejected reservations in production?

Not every change requires revisiting every model. Engineers identify the properties that a proposed change could affect and determine which models, analyses, and validation activities are warranted.

The models must also remain consistent with the system and with one another over the properties they share. A deployment model that omits a newly introduced service may invalidate a failure analysis. A changed data representation may invalidate an assumption in an authorization model.

*Suppose the semester project were deployed across ten organizations rather than one. Which engineering concerns would become more important, and which models would you build or revise?*

## Engineering controlled change

Software engineering involves making changes while preserving the properties that must continue to hold. Throughout the life of a system, engineers introduce new requirements, revise designs, respond to failures, and reconsider earlier decisions in light of new evidence.

![A proposed change passes through five engineering activities, any of which may be delegated, inside a boundary of authority that is not.](figures/engineering-controlled-change.svg)

Engineering work can also improve our capacity to undertake subsequent engineering work. Specifications preserve knowledge about obligations. Architectural models support change-impact analysis. Regression tests detect recurring defects, and deployment gates enforce release policies. Runbooks preserve knowledge about operating the system.

When a failure occurs, engineers can examine the engineering environment that permitted it and determine whether additional models, obligations, measurements, or controls would reduce the likelihood of recurrence. We called this process governance conversion.

We studied technical debt as a consequence of decisions that make future engineering more expensive. Engineering capital describes investments that make future engineering less expensive or less uncertain. Both can accumulate as a system evolves.

Like the software itself, engineering capital requires maintenance. Models can become inaccurate, tests can become obsolete, and controls can interfere with one another. Engineers must judge which investments remain worthwhile.

*What has your team accumulated this semester that would make the next change easier or safer than the last one?*

## The changing profession

Technological advances have repeatedly changed the organization of software engineering. Compilers removed the need to write machine instructions. Libraries and frameworks made existing implementations reusable. Cloud platforms made sophisticated execution environments available without requiring every organization to build its own infrastructure. Agents are making another capability available as a commodity: machine reasoning.

Agents can participate in requirements analysis, design, implementation, validation, and operational diagnosis. As the costs of these activities change, organizations will reconsider how they allocate engineering effort. Inexpensive implementation may justify greater investment in architectural modeling, validation, or engineering automation. As agents become more capable, the costs of those activities may decline as well.

Several directions are plausible. Some organizations will keep familiar development processes while using more capable tools. Others will adopt more extensive model-based engineering, or build agentic software factories. In some domains, inexpensive implementation may make short-lived, highly customized software economically attractive. These directions are not mutually exclusive: the arrangements that suit a disposable application differ considerably from those that suit financial infrastructure or medical software.

Engineering organizations may also reconsider their division of labor. An individual engineer may become responsible for work that previously required a team, while larger teams may devote more effort to coordination, shared engineering infrastructure, and assurance.

*As agents become more capable, how would you reorganize the work of an engineering team? Which decisions would you delegate, and how would you retain sufficient control over the resulting system?*

### From full-stack to full-system engineering

Full-stack engineering describes breadth across implementation layers, from the user interface through application logic, data management, and infrastructure. A full-stack engineer can take responsibility for realizing a feature across these layers.

As agents become more capable of performing this work, individual engineers may increasingly take responsibility for entire software systems. A full-system engineer can take a product concept and work through its requirements, architecture, design, implementation, validation, deployment, operation, and evolution. This requires reasoning about properties that span the system, including security, performance, reliability, and regulatory obligations.

![Two kinds of engineering breadth. Full-stack engineering spans the implementation layers of one feature, from user interface through application, data, infrastructure and deployment. Full-system engineering spans the engineering activities of a whole product, from requirements and obligations through architecture, implementation and validation, deployment and operation, to evolution. The two are different directions of breadth rather than more and less of the same thing.](figures/full-system-engineering.svg)

Full-system engineering builds on the technical breadth associated with full-stack engineering. Engineers need sufficient understanding of the underlying technologies to direct delegated work, evaluate its results, and recognize when intervention is necessary.

As delegation becomes more effective, the scope of engineering responsibility that an individual can assume may continue to expand. Work that previously required a team may become feasible for one engineer supported by agents and appropriate engineering infrastructure.

The breadth of this course was intended to prepare you for this kind of engineering work. We studied the engineering activities in Act I, how to delegate them in Act II, and the technical concerns of software systems in Act III.

*What additional expertise would you need to take engineering responsibility for an entire product?*

## Careers in software engineering

Software engineering covers a wide range of professional activity. Your first position may emphasize implementation. As you gain experience, your responsibilities and technical interests are likely to change.

### Technical and managerial directions

Many engineering organizations distinguish a technical path from a managerial one.

![A shared early trunk forks into a technical and a management ladder of equal height, joined by a lateral move between the two paths.](figures/engineering-career-paths.svg)

On the technical path, engineers progress through senior, staff, principal, and distinguished positions. Responsibilities expand from individual components to architectural decisions, cross-system technical problems, engineering practice, and technical leadership. Some organizations employ distinguished engineers and technical fellows whose responsibilities include assessing new technologies for their engineering and commercial value.

On the managerial path, engineers become engineering managers, directors, and executives. Responsibilities increasingly concern people, organizational capability, resource allocation, coordination, and engineering strategy.

Technical leaders increase their contribution by applying technical expertise to problems of increasing scope, from individual components to products, portfolios of products, and the technological direction of an organization. Engineering managers increase their contribution by improving the effectiveness of progressively larger groups of engineers.

Engineers may choose to remain at a particular level of responsibility. Movement between the technical and managerial paths is possible, although it may become more difficult as the expertise required by the two paths diverges. Titles and responsibilities vary among organizations.

### Developing engineering judgment

Junior engineers have traditionally developed expertise through implementation, investigation, code review, and participation in engineering decisions. As routine implementation is increasingly delegated to agents, engineering organizations face two distinct problems: how junior engineers can contribute productively today, and how they can acquire the expertise required to become senior engineers.

Delegation can help an engineer investigate more alternatives, conduct more experiments, and encounter more technical problems. It can also allow an engineer to complete work without acquiring the understanding that would support greater responsibility in the future.

*How did your use of agents this semester affect the engineering expertise you developed?*

### Roles and specializations

The activities studied in this course also correspond to professional specializations.

| Representative role | Engineering emphasis |
| --- | --- |
| Software engineer, application developer | Application behavior, design, realization, validation |
| Systems or embedded software engineer | Execution environments, hardware interaction, resource constraints |
| Software architect | System structure, interfaces, technical strategy |
| Data engineer | Information representation, transformation, storage, integrity |
| Platform or infrastructure engineer | Execution environments, deployment, engineering automation |
| Developer productivity or engineering systems engineer | Engineering tools, build and validation infrastructure, agentic engineering environments |
| Performance or reliability engineer | Resource behavior, failure analysis, system guarantees |
| Security engineer | Threat modeling, security mechanisms, assurance |
| Site reliability engineer | Observability, operational control, service reliability |
| Verification or quality engineer | Specification, analysis, validation, assurance |
| Research engineer | Investigation and development of new technical capabilities |

These roles overlap. A small organization may expect one engineer to cover many of them; a large one may staff specialized teams. The distinctions are directions for developing expertise rather than rigid professional categories.

## Continuing professional education

Software engineering draws on many areas of computer engineering and computer science. The engineering decisions we studied often require deeper technical knowledge than we could develop in a single course. Graduate study is one way to acquire that knowledge.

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

Expertise in operating systems helps an engineer reason about isolation and resource constraints. Expertise in distributed systems helps an engineer reason about consistency and recovery. Expertise in formal verification provides techniques for establishing properties that testing alone may not establish. Such technical depth complements the broad engineering perspective developed in this course.

Graduate study is not the only means of acquiring technical depth. Engineers read books and technical papers, attend seminars and conferences, and experiment with emerging technologies. Make time for these activities as part of your professional work, rather than undertaking them only when a particular problem requires additional knowledge.

> Software engineers shall participate in lifelong learning regarding the practice of their profession and shall promote an ethical approach to the practice of the profession.
>
> — ACM/IEEE-CS Software Engineering Code of Ethics and Professional Practice, Principle 8: Self

*Which engineering problems did you find most interesting this semester, and what additional technical knowledge would help you address them?*

## Closing questions

Engineers occupy a position of trust because the people who depend on their work often cannot evaluate it independently. As you enter the profession, distinguish your capability to perform an activity, your authority to make a decision, and your responsibility for its consequences.

1. How has your understanding of software engineering changed this semester?
2. What would you do differently if you were beginning your semester project again?
3. How do you expect engineering work to change as agents become more capable?
4. What responsibilities will you have as a professional engineer?
5. What kind of engineer would you like to become?

The technologies you use as engineers will change considerably during your careers. Some of the techniques we studied this semester will become obsolete, and you will learn others that do not yet exist. I hope this course has given you a way to approach new engineering problems, to judge the suitability of the techniques available to you, and to recognize the responsibilities you assume when you build systems for other people.
