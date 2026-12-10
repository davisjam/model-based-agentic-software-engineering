---
title: Syllabus
week:
mage_readings: []
objectives: []
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: ready
readings:
  groups:
    - heading: Engineering foundations
      note: Individual lecture pages identify topic-specific reading selections.
      items:
        - cite: davis2026mage
          annotation: MAGE connects engineering models, evidence, and controls to the practical work of directing agents.
        - cite: davis2026sehandbook
          annotation: The handbook develops the engineering decisions behind requirements, design, verification, and the evolution of software systems.
        - cite: sommerville2016
          annotation: Sommerville provides a broad reference for the software engineering concepts used throughout the course.
    - heading: Engineering practice
      items:
        - cite: winters2020
          annotation: Google's engineering practices illustrate how teams manage change, testing, and collaboration over a system's lifetime.
        - cite: brooks1995
          annotation: Brooks examines the coordination and design problems that make software projects difficult. Consider which observations depend on the cost of implementation and which remain relevant when it is delegated.
    - heading: Design and construction
      items:
        - cite: gof1994
          annotation: Design patterns give names to recurring design problems and their solutions. Attend to the tradeoffs and circumstances that make a pattern useful.
        - cite: mcconnell2004codecomplete
          annotation: McConnell connects everyday construction decisions to software quality, covering design, defensive programming, debugging, and refactoring.
materials:
  - title: Syllabus slides (first-day framing)
    src: materials/0-1-Syllabus.pptx
---

# Software Engineering

This reference syllabus describes the MAGE software engineering curriculum as a semester-long course. It is based on ECE 30861 — Software Engineering at Purdue University.

See the [Calendar](calendar.md) for sequencing, [Lectures](../lectures/index.md) for instructional materials, the [Semester Project](../project/index.md) for project materials, and [Assessment](../assessment/project-assessment.md) for project and oral-exam guidance.

## Course description

Software engineering studies how to design, build, evaluate, operate, and evolve software systems.

The course covers:

- software process and teamwork;
- requirements and specification;
- architecture and design;
- implementation and representation;
- validation and assurance;
- deployment, operations, and security;
- maintenance and evolution; and
- professional judgment.

Students apply these ideas throughout a semester-long team project. Generative AI is used throughout the software engineering lifecycle.

## Teaching goal

The course emphasizes **engineering control and judgment**: students learn not only software engineering practices, but how to understand and direct a complex software system, evaluate the evidence for its behavior, and decide which engineering practices and tradeoffs fit the system and why.

Topics are therefore organized around engineering problems, tradeoffs, and evidence rather than as a catalog of techniques. GenAI makes this emphasis especially important because substantial implementation work can be delegated while responsibility for the resulting system cannot.

MAGE provides one framework for reasoning about this shift. The course does not require adopting the MAGE framework.

## Intended audience and prerequisites

This is a first course in software engineering for students who already have substantial programming and project experience.

The Purdue course assumes:

- upper-level undergraduate standing;
- substantial programming experience;
- preparation in data structures and algorithms; and
- prior experience completing nontrivial engineering projects.

It does not assume prior coursework in software engineering.

The semester project relies on this prior project experience. If you are reusing this course, account for this distinction: students with less project experience will need a smaller project or more implementation scaffolding.

## Course learning outcomes

By the end of the course, students should be able to:

1. Choose and justify a software process for a given engineering context.
2. Develop and validate requirements and specifications.
3. Design and justify a software architecture.
4. Evaluate software using appropriate forms of evidence.
5. Defend engineering decisions made during a team software project.

## Course structure

The curriculum has three acts:

- **Act I — Foundations:** process, teamwork, requirements, architecture, design, and validation, concluding with engineering decision-making and metrics.
- **Act II — Delegation and Control:** how engineers retain control of systems they no longer write line by line — directing agents, representing what matters, making obligations enforceable, and learning when reality disagrees.
- **Act III — Engineering Software Systems:** applying those methods to the technical concerns of a software system — execution environments, data, architecture, dependencies, performance, reliability, security, and operation.

See the [Calendar](calendar.md) for one 16-week sequence.

## Assessment

The course uses three forms of assessment:

- **Semester Project:** sustained team application of the course material.
- **Oral Exams:** individual explanation and defense of engineering decisions.
- **In-class Activities:** formative practice with course concepts.

The oral exams complement the team project by assessing each student's individual command of the system and the engineering judgment behind it. This distinction is particularly important when students use generative AI: the quality of a team's engineering deliverables does not necessarily reflect the knowledge and competencies acquired by its individual members.

## Reference grading scheme

The Purdue Fall 2026 offering used:

- 75% — Semester Project
- 15% — Oral Exams
- 10% — Class engagement

These weights are an example, not a requirement of the curriculum.

## Generative AI and personal responsibility

Students use generative AI throughout the software engineering lifecycle.

Students remain responsible for:

- the systems they submit;
- the engineering decisions embodied in them;
- demonstrating sufficient command of those systems to explain, evaluate, and defend their engineering work; and
- developing their own knowledge, technical competencies, and engineering judgment.

This course employs project-based learning. The project is designed not only to produce a working software system but also to develop the knowledge and abilities of the engineers who produce it. Some material is deliberately left for students to learn through investigation, experimentation, and experience.

Generative AI makes it possible to complete engineering tasks without acquiring the knowledge or developing the competencies that those tasks would otherwise require. A successful project outcome is therefore not necessarily evidence of successful learning.

Students are expected to use generative AI in ways that advance both the project and their own education. This includes identifying gaps in their understanding, studying unfamiliar concepts and mechanisms, and developing the ability to reason independently about their engineering decisions. When an agent performs work that would otherwise have been a learning opportunity, students should consider what they need to learn from that work.

Delegating work to an agent does not delegate professional responsibility. Nor does it relieve students of responsibility for their own learning.

## Technology

Students need access to:

- a modern software-development environment; and
- a capable generative-AI system suitable for software engineering.

Specific tools and vendors are left to the course offering.

## MAGE Workbench

The MAGE Workbench is an interactive environment for applying the models and engineering activities
introduced in this course. You will use it to construct and inspect engineering models, work through
selected course examples, and experiment with MAGE concepts directly.

The Workbench is available from the **MAGE Workbench** link in the left-hand navigation.
