---
title: Architecture
readings:
  groups:
  - heading: Engineering foundations
    items:
    - cite: davis2026mage
      locator: §§1.3–1.4
      annotation: Architectural decisions settle some choices and create obligations for later work. Identify
        a relationship that protects a requirement and an arrangement that remains a design choice.
      target: '{mage:1.3} and {mage:1.4}'
    - cite: davis2026sehandbook
      locator: '"Architecture"'
      annotation: Connect architectural decisions to consequential properties and risks. Compare alternative
        decompositions by the evidence each allows you to obtain.
      target: '[The Software Engineering Handbook, "Architecture"](https://davisjam.github.io/model-based-agentic-software-engineering/book/se-handbook/06-architecture.html)'
  - heading: Architecture and risk
    items:
    - cite: fairbanks2010
      annotation: Read §§1.1–1.6, §§2.1–2.3, and §§15.1, 15.5–15.6. Follow the connection between engineering
        risk, the choice of architectural models, and the analyses those models support.
  - heading: Reasoning from architecture
    items:
    - cite: kruchten1995
      annotation: Read the introduction, Figure 1, and two or three views. Ask which engineering question each
        view answers and what information it can omit.
    - cite: abowd1996scenario
      annotation: Shows how scenarios exercise an architecture before a complete implementation exists. Trace
        the connection between the question, the representation, and the conclusion the analysis supports.
    - cite: kazman2000atam
      annotation: Architecture must reconcile competing qualities. Examine how ATAM exposes interactions among
        performance, availability, security, and modifiability instead of evaluating each in isolation.
  - heading: Architecture in practice
    items:
    - cite: wan2023archpractice
      annotation: An empirical account of architecture practice across 21 organizations. Compare the value
        of architectural knowledge with the practical difficulties of maintaining its representations and tools.
  - heading: Architecture Meets GenAI
    items:
    - cite: davis2026mage
      locator: §5.2, "One Problem, Many Models"
      annotation: Follow DocAble from a resource failure through architectural changes. Distinguish choosing
        a design from constructing models that let the engineer investigate its consequences.
      target: '{mage:5.2}'
exercises:
  - title: Two plausible organizations for one specification
    slug: two-organizations
    about: 'You receive the specification for a sleep-advice service and sketch an architecture for it: the major
      parts, the boundaries between them, and the interactions across those boundaries. Produce TWO plausible
      organizations, and do not converge on one yet. Five obligations constrain the sketch — advice returns within
      two seconds, raw sleep data is never disclosed to sharing recipients, the illness model is expected to
      change independently, a sharing failure must not prevent local advice, and a weekly summary must reflect
      a consistent seven-night window. One specification admits more than one machine, and those obligations
      are what let you argue between them.

      '
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ''
status: draft
materials:
- title: Lecture slides — Architecture
  src: 1-6-Architecture.pptx
---

**Premise.** *Architecture organizes one acceptable realization so that its obligations can coexist.*

A specification tells us what an acceptable realization must accomplish, but it deliberately leaves many choices about the system's organization open. Architecture identifies consequential parts, assigns responsibilities, establishes boundaries and interfaces, and constrains how the parts may interact. Those choices matter because obligations such as performance, security, reliability, and expected change can interact: an organization that serves one property well may make another harder to achieve.

Architecture is where engineers make those obligations coexist. Its choices create affordances and constraints for the engineering work that follows. A boundary may make a change easier to isolate while making coordination harder. A communication rule may improve failure isolation while weakening consistency. An architectural decision therefore does more than describe a system: it changes the space of designs available to its parts.

## From specification to one system

Specification deliberately separates different engineering questions. A state model may describe legal transitions, a schema may constrain information, and timing requirements may bound when an operation must complete. This separation is useful because each representation makes a particular property easier to state and examine.

Architecture must bring those obligations back together in one coherent realization. This does not mean mechanically combining specification models into an architecture. Engineers instead choose an organization in which the specified properties can coexist, deciding which responsibilities belong together, where boundaries should fall, and how information and control should move between the resulting parts.

## The questions architecture must answer

An architecture makes consequential choices that should constrain the engineering work below it. Four questions are particularly important:

1. **What are the major parts, and what is each responsible for?** Decomposition makes local reasoning possible. A useful part has a responsibility that can be understood without reconstructing the entire system.
2. **Where should the boundaries go?** Boundaries determine what must be reasoned about together and what can vary independently. Things may belong together because they change together, must remain consistent together, execute together, fail together, scale together, or must be secured together. These considerations can conflict, so there is rarely one mechanically correct decomposition.
3. **How may the parts interact?** Interfaces and dependency rules determine which information and assumptions can cross boundaries. The goal is not to eliminate coupling: useful systems necessarily contain interacting parts. Architecture instead decides where coupling belongs and which dependencies should be difficult to introduce accidentally.
4. **What properties must the organization support?** Architectural choices must ultimately be justified by engineering obligations. Performance may favor one organization while modifiability, availability, security, or expected evolution favors another. The central question is therefore not whether an architecture follows a familiar pattern, but whether its structure helps the system satisfy the properties that matter.

A useful summary question is: *Where should we draw boundaries so that the interactions and changes we expect are easy, while the interactions and changes we do not want are difficult?*

Architectural boundaries can also become units of engineering ownership, so a decomposition affects not only coupling within the software but the coordination required among the people who build and maintain it.

What makes a decision architectural is not a particular notation or a fixed level of abstraction. It is that the decision establishes consequential organization within which further engineering decisions will be made.

## Architectural patterns provide alternatives

Many architectural problems recur, and engineers have developed recurring organizations that offer different ways of addressing them.

Experience with these recurring organizations gives engineers useful expectations about their consequences. A **layered organization** can provide comprehensible dependency rules but obstruct interactions that naturally cross the layers. A **shared repository** can simplify consistency while creating a central dependency. **Event-based communication** can reduce direct coupling while making ordering and end-to-end behavior harder to reason about. **Ports and adapters** can isolate domain behavior from infrastructure choices while introducing additional interfaces and indirection. None of these consequences makes one organization generally superior to another; they matter according to the properties required of the particular system.

Prior experience does not determine what will happen in a particular system. A pattern may suggest that one organization will improve change isolation or reduce coupling, for example, without establishing how much improvement will result or whether another consequence will matter more.

The important skill is therefore not recognizing pattern names. For any proposed organization, ask:

1. *What are the parts, and how may they interact?*
2. *What does this organization make easier?*
3. *What does it make harder?*
4. *What properties can we now analyze?*

## Choosing among acceptable architectures

Several architectures may satisfy the specification while differing in performance, reliability, changeability, cost, and other consequential properties. First eliminate alternatives that violate a constraint: an inadmissible architecture is not a tradeoff. Then eliminate alternatives that are dominated by another acceptable choice. What remains are genuine tradeoffs requiring engineering judgment.

Uncertainty need not remain a bet. If an unresolved question could change the choice, ask what evidence would distinguish the alternatives and whether obtaining it is worth the cost. Models, prototypes, analyses, and measurements buy information about consequential choices. As Generative AI lowers the cost of producing such evidence, more architectural questions become worth investigating.

## Architecture makes some system properties analyzable

Architectural choices affect properties such as performance, reliability, security, and modifiability, but recognizing that relationship is only the beginning. A useful architectural model can make the relationship explicit enough to analyze. Which model is useful depends on the question, so an architecture cannot generally be captured by one privileged view. For example, a dependency model can show whether a proposed boundary actually isolates a component from expected changes elsewhere in the system. A data-flow model can expose which components and communication steps lie on a latency-sensitive path. A deployment model can expose which failures can affect multiple parts of the system at once.

Architectural claims can be supported at different levels. A pattern may provide a reasoned expectation based on prior engineering experience: a particular organization should make a change more local. An analytic model can support a stronger structural argument, such as establishing that no dependency crosses a proposed boundary. A quantitative model can go further when the relevant quantities can be represented: service times, communication costs, arrival rates, or failure probabilities can support predictions about latency, capacity, or reliability before the complete system has been implemented. Finally, measurements from an implemented system provide observed evidence about its actual behavior.

The point is not that an architectural model predicts the finished system perfectly. Its conclusions are only as good as the representation and assumptions on which they depend. Rather, architectural models give engineers an opportunity to turn some consequential choices from matters of judgment alone into questions that can be examined before committing to an implementation.

## Measurement for decision-making

Analysis supports the choice; once the parts run together, a second kind of evidence becomes available. Architectural decisions predict properties that emerge from composition, and each prediction implies an observation. If the architecture claims a request completes within 200 milliseconds, traces show how that budget is actually spent along the path. If a boundary is meant to isolate failure, an injected fault or an unplanned incident shows whether the failure stayed inside. If two components are meant to evolve independently, version-control history shows whether changes keep touching both.

Measure at the scope where the claimed property exists. Component latencies do not establish end-to-end latency when queuing dominates the path, and individually available services do not establish an available system when dependencies fail together. A dashboard of healthy component metrics is compatible with an unhealthy system. When observation repeatedly disagrees with the prediction, the organization that produced the prediction is what should be reconsidered.

## From architecture to design

Architecture deliberately does not decide everything. Once engineers have chosen the consequential organization of a system, each part must still realize the responsibility assigned to it. Some choices are constrained by the architecture. Others may already be settled by conventions and mechanisms that apply throughout the engineering environment. Still others remain deliberately open.

Architecture organizes responsibilities, boundaries, and interactions without determining the mechanisms by which each part will fulfill its responsibility. Design inherits that organization and chooses among the mechanisms that remain available.

The relationship is recursive. A subsystem that appears as one part in a system architecture will itself require architectural decisions if it remains too large to reason about directly. Conversely, detailed design may reveal that an apparently local choice has consequences beyond the part: perhaps available implementations conflict with another component, frustrate a required system property, or require a decision to be made consistently across the system. In that case, design has exposed an architectural question.
