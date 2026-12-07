---
title: Semester Project — Overview
week:
mage_readings: []
objectives: []
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: draft
materials:
  - title: Project overview slides (ECE 30861)
    src: materials/Purdue-ECE-30861-Project_Overview.pptx
---

The semester project asks students to develop a software system in response to an external obligation. A semester gives us limited time to teach engineering theory and to apply it in a substantial project. Delegating some realization work makes ambitious projects worth considering, but students must still determine what should be built, justify their decisions, and establish evidence about the result.

A regulation supplies an authentic starting point without supplying a product specification. Students investigate whose work it affects, what those people need to accomplish, and where software could help. They then select a feasible undertaking, establish its obligations, explore designs, and develop and evaluate the system. Evidence from implementation and use can require them to revisit the scope, specification, or design. The [candidate projects](candidate-projects.md) provide four such starting points; a project addresses selected obligations within a justified scope, rather than claiming to settle every legal or organizational question raised by its regulation.

In the Purdue course, teams working from the same regulation form a **pod**. They negotiate a shared specification, implement independently, and **cross-test** their systems. An apparent agreement becomes more informative when another team tries to build or evaluate against it: disagreements can expose an implementation defect, an ambiguous obligation, or an inadequate test. See [Project Assessment](../assessment/project-assessment.md).

Students develop both the product and the engineering environment used to change it. Models preserve relevant decisions; tests and other controls provide evidence and govern subsequent work. An agent can help construct this machinery as well as the product. Students decide which obligations need protection, how much evidence is sufficient, and what to revise when the machinery proves inadequate. These choices apply MAGE throughout the project without prescribing a single sequence of engineering activities.

## Adapting the project

The reusable approach combines an open engineering problem, explicit obligations, independent evaluation, and evidence that students can explain. An instructor can adjust the problem’s scope, available infrastructure, and degree of delegation to the students’ preparation. The [reference course](../reference-course/index.md) describes one implementation at Purdue; its calendar, staffing, team sizes, and submission arrangements are course choices rather than requirements of the approach.

In that course, teams contain 3–5 students (default size 4). The phase descriptions below retain the concrete instructions and deliverables used there. Teams investigate a regulation, negotiate scope and shared interfaces within their pod, make their own design decisions, and defend the resulting system and evidence.

## Project goals

The project gives students experience:

- carrying an ambiguous external obligation through the software engineering lifecycle;
- working in a software team;
- using GenAI throughout engineering work; and
- building and defending a working software system.

## Phases

The project is organized into seven phases. Phases 0–2 are specified by the instructors. In Phases 3–5, teams negotiate milestones with their pod based on the shared scope and delivery cadence.

- **Phase 0** — Form a team and select a regulation. Communicate with us your project partner preferences (pairs of 2 or teams of 4), and indicate your regulatory preferences and LLM license capacity. As needed, you will be assigned additional partners, as well as to a pod with other teams working on the same regulation.
- **Phase 1** — Understand the problem in sync with your pod. Study the regulation, investigate the problem space, identify stakeholders and opportunities for software, and develop candidate project concepts with your pod.
- **Phase 2** — Scope and design the project in sync with your pod. Working with your pod, converge on a common problem and system scope that every team in the pod will independently implement. Establish shared requirements, interfaces, and success criteria sufficient to make the resulting systems independently testable against one another. Each team will then make its own design and implementation decisions and develop a feasible plan for the remainder of the semester.
- **Phase 3** — Milestone agreed within the pod. Define and complete a meaningful engineering milestone appropriate to your project.
- **Phase 4** — Milestone agreed within the pod. Define and complete the next meaningful engineering milestone, incorporating evidence and feedback from your work so far.
- **Phase 5** — Milestone agreed within the pod. Define and complete your final development milestone, including appropriate automated testing and validation.
- **Phase 6** — Ship and demonstrate. Deliver the completed prototype, demonstrate what it does, present evidence supporting its quality, and reflect on the engineering decisions that produced it.

## Project schedule

The reference course schedules the project across the semester as follows:

| Week | Project milestone |
|---|---|
| 1 | Phase 0: Team formation and regulation selection |
| 2 | Phase 1: Study & Scoping begins |
| 3 | Phase 1 due: Requirements, feasible scope, and problem analysis |
| 4 | Phase 2: Specification & Planning begins |
| 5 | Phase 2 due: Shared specification, validation targets, and implementation plan |
| 6 | Phase 3 begins |
| 8 | Phase 3 due: Milestone delivery and test run |
| 9 | Phase 4 begins |
| 10 | Phase 4 due: Milestone delivery and test run |
| 11 | Phase 5 begins |
| 13 | Phase 5 due: Milestone delivery and test run |
| 14 | Phase 6 begins |
| 16 | Phase 6 due: Final system and documentation |

Teams negotiate the Phases 3–5 milestones with their pod so that independently developed systems can be cross-tested at the common delivery points.

## Deliverables and Assessments

### Deliverables

Teams will produce a collection of engineering artifacts appropriate to their project, including:

1. Software artifacts
    1. System specification as models
    2. A working implementation realizing their specification
    3. Automated validation, including static and dynamic tests
2. Documentation
    1. Design documents
    2. Assurance cases
        1. Regulatory compliance
        2. Cybersecurity

The specific artifacts will develop over the course of the project and will depend in part on the project your team chooses to pursue.

### Assessment

The team will be assessed based on the quality of its deliverables.

Team members will typically receive the same grade on:

- Software artifacts
- Reports

Team members will receive individual grades on the two oral exams associated with the project.

A portion of the project grade will be based on automated dynamic testing within your pod. This will assess:

- **Your tests on your system:** the quality and effectiveness of the tests your team develops.
- **Your tests on other systems:** how effectively your tests exercise and identify problems in your podmates' systems.
- **Other teams' tests on your system:** how well your system performs when tested independently by your podmates.

This structure rewards both building a system that works and developing tests capable of evaluating independent implementations of the same specification.
