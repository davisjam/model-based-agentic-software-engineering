---
title: Validation
readings:
  groups:
  - heading: Engineering foundations
    items:
    - cite: davis2026mage
      locator: §§1.2 and 1.5
      annotation: Verification and validation answer different questions. For a project claim, distinguish
        evidence of conformance to the specification from evidence of suitability for the stakeholder’s need.
      target: '{mage:1.2} and {mage:1.5}'
    - cite: davis2026sehandbook
      locator: '"Validation"'
      annotation: Distinguish evidence that an implementation satisfies its specification from evidence that
        it serves its intended use. Consider how different evaluation methods support those judgments.
      target: '[The Software Engineering Handbook, "Validation"](https://davisjam.github.io/model-based-agentic-software-engineering/book/se-handbook/08-validation.html)'
  - heading: Review and testing in engineering practice
    items:
    - cite: winters2020
      locator: chaps. 9 and 11–14
      annotation: Read Chapter 9 and Chapters 11–14. Compare what code review, unit tests, test doubles, and
        larger-scale tests establish, and what remains outside each practice’s reach.
      target: '[Software Engineering at Google, Chapter 9](https://abseil.io/resources/swe-book/html/ch09.html)
        and [Chapters 11](https://abseil.io/resources/swe-book/html/ch11.html), [12](https://abseil.io/resources/swe-book/html/ch12.html),
        [13](https://abseil.io/resources/swe-book/html/ch13.html), and [14](https://abseil.io/resources/swe-book/html/ch14.html)'
  - heading: Human attention is a finite validation mechanism
    items:
    - cite: warm2008vigilance
      annotation: Sustained vigilance consumes attention and imposes workload. Consider the implications for
        reviewing a growing stream of generated changes, especially when defects are rare.
  - heading: 'Fuzz testing: let unexpected inputs find the failures'
    items:
    - cite: miller2022fuzz
      annotation: Simple unexpected inputs still reveal failures decades after the original fuzzing experiments.
        Examine why this strategy remains effective despite improvements in languages and development tools.
  - heading: 'Property-based testing: state the property, search for counterexamples'
    items:
    - cite: cockx2020quickcheck
      annotation: QuickCheck generates inputs to challenge stated properties and shrinks failures to simpler
        examples. Focus on what the engineer must specify when generating tests becomes inexpensive.
    - cite: claessen2000quickcheck
      annotation: The original QuickCheck paper explains the design and use of randomized property testing.
        Compare its examples with the introductory tutorial.
    - cite: anthropic2026propertytesting
      annotation: A contemporary application of agents and property-based testing. Examine the distinction
        between generating code and specifying properties that can expose its defects.
    note: Cockx introduces the technique most directly. Claessen and Hughes is where it originates, and the
      Anthropic write-up shows what it looks like in an agentic setting; together they explain how a method
      from 2000 came to matter again.
  - heading: 'Differential testing: create an oracle by comparison'
    items:
    - cite: mckeeman1998differential
      annotation: Differential testing compares implementations when individual expected answers are difficult
        to specify. Investigate what disagreements establish and which shared errors they may leave undetected.
  - heading: 'Model checking: search the behaviors of a model'
    items:
    - cite: palshikar2004modelchecking
      annotation: Model checking explores modeled behaviors and produces counterexamples when a property fails.
        Distinguish exhaustive evidence about the model from evidence about the implemented system.
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ''
status: ready
materials:
- title: Lecture slides — Validation
  src: 1-8-Validation.pptx
---
**Premise.** *Validation asks what evidence is sufficient to deliver a software system into the world.*

Software's updateability changes the economics of validation. Engineers can sometimes deliver under uncertainty, observe what happens, and repair what they discover. But an update repairs the software, not necessarily the consequences of its previous behavior. It cannot recover money already lost, make disclosed information private again, or reverse a physical injury.

Validation therefore does not seek certainty before every delivery. It asks what evidence is sufficient for *this* delivery. That requires several related judgments: what is at stake, which claims require confidence, where those claims exist, what evidence can bear on them, how strong that evidence is, and how much uncertainty engineers can responsibly carry into the world.

## What is at stake?

Consequence establishes an evidentiary burden. A graphical defect in a game, a TODO application that loses information, and a medical device that delivers an incorrect dose do not demand the same assurance because being wrong does not have the same consequences.

Engineers must consider both the severity of a possible consequence and how directly the software can cause it. Almost any defect can be connected to serious harm through a sufficiently long chain of events, but that does not make every defect safety-critical. An incorrect radiation dose can directly injure a patient; a graphical glitch does not acquire the same significance merely because an annoyed user might subsequently act badly. More severe and more directly caused consequences generally demand stronger evidence.

Reversibility matters as well. Some failures can be repaired cheaply after delivery; others leave consequences that an update cannot undo. Demanding more assurance than the stakes warrant wastes resources and delays useful software; demanding too little transfers unjustified risk into the world.

The question is therefore not *can we prove the system correct?* It is *what uncertainty can we responsibly carry through this delivery?*

## Where must we establish confidence?

Validation begins with claims, not techniques. Specification states what the machine must do under assumptions about its environment; requirements identify outcomes promised in the world. Validation asks what evidence bears on those claims and where that evidence must attach.

Evidence can exist at several scopes. For a payment system required to charge a submitted payment at most once, engineers might obtain local evidence that an idempotency component rejects duplicate identifiers, compositional evidence about interacting retry mechanisms, system evidence at the assembled service boundary, and world evidence about the payment provider's actual semantics.

Smaller scopes make failures cheaper to reproduce, localize, and diagnose. But some properties exist only in composition. Components can each satisfy local latency budgets while their end-to-end path exceeds its system budget; individually correct mechanisms can interact incorrectly; machine-side evidence cannot establish that an environmental assumption actually holds.

Validate a property at the smallest scope capable of establishing it — but no smaller.

The familiar terms *unit*, *integration*, *system*, and *acceptance* describe roughly these scopes. They tell us where evidence attaches, not how that evidence was obtained.

## How can we obtain evidence?

Scope and evidence mechanism are independent choices. Engineers can obtain evidence through several mechanisms:

- **Dynamic testing** observes selected executions. Its limitation is sampling: executions not performed remain unobserved.
- **Static analysis** reasons about possible behavior without executing it. Its conclusions depend on the abstraction and guarantees of the analysis.
- **Human review and inspection** contribute semantic knowledge and judgment that may not be encoded mechanically, but human attention is finite.
- **Formal methods** reason mechanically over explicit models and properties. Their guarantees extend only as far as the model, property, assumptions, and bounds.
- **Measurement and experimentation** obtain quantitative evidence under stated conditions.
- **Operational observation** obtains evidence from the deployed system in its actual environment, after exposure to consequences has begun.

No mechanism simply establishes that the software is correct. Each observes or reasons about different aspects of the system and leaves different uncertainty behind.

Dynamic testing introduces another choice: the validation strategy. Executing a program is usually cheap; deciding whether the result is correct can be difficult. The available oracle determines which executions can practically be searched. Example-based testing supplies known expected answers. Property-based testing states what should hold across generated executions; sometimes the useful property relates several executions, such as how an image operation should behave after its input is rotated. Differential testing obtains an oracle by comparing independently developed implementations. Fuzzing uses weak failure signals such as crashes, hangs, and assertion failures to search enormous spaces of unusual inputs.

Choose the strategy for the uncertainty you need to reduce.

## How strong is the evidence?

Neither the name of a technique nor the quantity of evidence establishes its strength. Engineers must ask what the evidence actually supports.

Important dimensions include **coverage** — how much relevant behavior was examined; **detection power** — whether the evidence would expose the failure of interest; **representativeness** — whether the conditions resemble delivery; **scope** — whether the evidence attaches where the property exists; **independence** — whether several pieces of evidence share the same potentially mistaken assumption; and **residual uncertainty** — what consequential possibilities remain unresolved.

These distinctions matter increasingly as evidence becomes cheap to generate. Ten thousand tests derived from one mistaken interpretation are not ten thousand independent reasons to trust that interpretation. They are one reason, repeated.

## Measurement for decision-making

Measurement requires the same care. A useful chain is:

**Property → Metric → Measurement → Evidence → Judgment**

A metric specifies how observations will bear on some aspect of a property. A measurement applies that metric under particular conditions. The resulting value becomes evidence only through the property, metric, and conditions that give it meaning. A measured p99 latency of 420 milliseconds matters because, for example, an architectural model bounded that path at 500 milliseconds under a stated workload.

A disagreement between model and measurement is itself information. The implementation may be defective, an assumption may be false, the model may be incomplete, or the metric may not represent the property we thought it did.

## When is the evidence enough?

Evidence must ultimately support an action. For quantitative properties, engineers can reason about margin: the separation between expected or observed behavior and an unacceptable boundary. A system measuring 420 milliseconds against a 500-millisecond limit is in a different position from one measuring 499 milliseconds, even though both currently satisfy the requirement. The defensible margin must also account for relevant uncertainty in workloads, measurements, models, and operating conditions.

Not every software failure has a useful numerical margin. Software behavior is often discrete: one unexpected transition, malformed message, or missing authorization check can move execution onto a qualitatively different path. Engineers therefore also build containment into systems. Interfaces, isolation, permissions, transactions, resource limits, timeouts, staged rollout, and rollback do not prove that enclosed software is correct. They limit what an unanticipated failure can affect.

For quantitative uncertainty, ask how much margin remains. For discrete and unanticipated behavior, ask how far failure is permitted to propagate.

The final judgment considers the consequential claims, the strength of the evidence supporting them, remaining margin, containment, consequence, and reversibility. Several actions may follow:

- **Deliver** when the evidence justifies accepting the remaining uncertainty.
- **Gather more evidence** when additional information could materially change the decision.
- **Change the system** when reducing the risk is preferable to gathering more evidence about it.
- **Revisit an upstream decision** when the evidence exposes a problem with a requirement, specification, architecture, or design.
- **Refuse** when no available course makes delivery professionally defensible.

A failed validation therefore need not mean *test more*. Evidence can tell engineers that the implementation should change, that an architectural assumption was wrong, or that a commitment itself should be reconsidered.

Delivery does not end the argument. Operation produces new measurements, incidents, and observations, and changes to the software can invalidate evidence obtained for an earlier realization. Continuing to deliver is therefore another engineering decision under the evidence now available.

Validation asks what must be true, where evidence for that claim must attach, what evidence we have obtained, how strong it is, and whether it is sufficient to act.
