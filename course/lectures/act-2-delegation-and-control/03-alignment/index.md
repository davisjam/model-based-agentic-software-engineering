---
title: Alignment
readings:
  groups:
    - heading: The Alignment principle
      items:
        - cite: davis2026mage
          locator: '§§4.3.4–4.3.7 and §4.5'
          annotation: 'MAGE, Chapter 4, §§4.3.4–4.3.7 and {mage:4.5}. The later control mechanisms, and what happens once accumulated controls become a system in their own right. Read it after the principle itself has landed: it shows the principle applied repeatedly until the controls acquire their own structure, which is where the chapter stops being about one check and starts being about a substrate.'
        - cite: davis2026mage
          locator: 'chap. 4 introduction, §§4.1–4.3.3, and §4.4'
          annotation: '{mage:4.1} and {mage:4.4} Davis, 2026. Read the chapter 4 introduction, §§4.1–4.3.3, and §4.4. The opening sections establish the core Alignment account: obligations become enforceable through checks and controls placed where they can be decided; §4.4 shows the governed environment accumulating controls through experience.'
    - heading: Place the check where the semantics exist
      items:
        - cite: saltzerreedclark1984e2e
          annotation: 'Saltzer, Reed, and Clark, ["End-to-End Arguments in System Design"](https://doi.org/10.1145/357401.357402) (1984). The placement rule in an older register: place a function where the semantics needed to decide it exist, not merely as early or as low as possible. Ask what plays the role of the "ends" when the system is an engineering environment rather than a network.'
    - heading: Control as an engineering tradition
      items:
        - cite: leveson2003stamp
          annotation: 'Leveson, Daouk, Dulac, and Marais, ["Applying STAMP in Accident Analysis"](readings/leveson-stamp-accident-analysis-2003.pdf) (2003). STAMP treats an accident as the failure of a control structure, not a chain of component faults. Read it for the shape of the argument: safety emerges from a control structure that enforces constraints through feedback and intervention. This is a pre-agent engineering tradition for the central idea of Alignment: consequential obligations can be backed by controls outside the actor whose behavior they govern.'
    - heading: The organizational precedent
      items:
        - cite: simons1995control
          annotation: 'Simons, ["Control in an Age of Empowerment"](https://hbr.org/1995/03/control-in-an-age-of-empowerment) (1995). Management faced the delegation problem before software agents existed: how can people receive meaningful autonomy while the organization retains control over consequential obligations? Read Simons for the idea that delegation and control are complements rather than opposites, and ask what transfers when the delegatee is a software agent.'
exercises:
  - title: Design the alignment for the Modeling-lab models
    slug: design-the-alignment
    about: |
      A team activity of ten to twelve minutes, run against the two models your team built in the
      Modeling lab — the device-firmware working-memory view, with three threads needing up to 20, 24
      and 27 KB against a 48 KB ceiling, and the thread-admission lifecycle view, in which the
      scheduler admits at most two threads awake. Choose one obligation from that lab and walk it
      along the chain from obligation to model to check to decision to control.

      1. How could the realization violate the obligation?
      2. Can you prevent that failure, or must you detect it?
      3. What would you check, and what evidence would let you decide?
      4. Where is the earliest boundary at which it is decidable?
      5. What should happen if the check fails?

      What you are after is a placement argument, not a list of controls.
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: ready
materials:
  - title: "Lecture slides — Alignment"
    src: 2-3-Alignment.pptx
---

**Premise.** *Alignment governs delegated work against the engineer's obligations.*

The previous units established two parts of this problem. Validation asked what evidence justifies an engineering judgment. Delegation asked what work and authority an engineer gives to another actor. Alignment asks how engineering obligations govern that delegated work: what the actor may do, what evidence the environment should collect, how that evidence should be evaluated, and what consequences should follow.

Software engineers already build this kind of control into their environments. A linter checks some properties while code is being written. A pre-commit hook can reject a change before it becomes a commit; a pre-push hook, before the work leaves the developer's machine. Continuous integration can evaluate the assembled change before merge. A deployment gate can inspect a release candidate before production accepts it. Runtime controls can restrict what the deployed system is permitted to do. These mechanisms operate at different boundaries because they can see different things: a linter may decide a property from one source file, an integration test may require the assembled system, and some properties become visible only after the system is running.

There is also a difference between asking for a property and checking it. A coding standard can tell an engineer not to introduce a forbidden dependency; an architectural check can reject that dependency. Only the check gives the obligation a consequence.

MAGE calls this broader practice Alignment: governing delegated work against the engineer's obligations.

**Alignment Principle.** Connect engineering obligations to mechanisms that constrain actions, produce evidence, evaluate that evidence, and, where appropriate, control admission.

## Guidance is not enforcement

Suppose an agent receives the instruction: do not merge unless the security tests pass. Placed in a prompt, project instructions, or a skill, this guidance may strongly influence behavior. But the reasoner can misunderstand it, forget it, or decide incorrectly that the condition has been satisfied. Connect the same condition to a merge gate and something different happens: the environment determines whether the merge proceeds.

Both are useful. Alignment asks which obligations matter enough, and can be evaluated reliably enough, that satisfying them should not depend solely on each future producer remembering and interpreting them correctly.

## Encoding and realization

The encoding–realization decomposition distinguishes adequately expressing engineering intent (*E*) from fulfilling the encoded obligations (*F*), given a representation *R*. Interpretation, planning, implementation, and correction all contribute to realization.

> **p<sub>R</sub> = P(E ∩ F | R) = P(E | R) · P(F | E, R)**

The equation concerns whether engineering intent is adequately encoded and fulfilled. It does not establish that the intent itself addresses the stakeholder’s need. An implementation can satisfy its specification yet remain unsuitable for use, a distinction central to Leveson’s treatment of system safety.

Modeling improves the conditions under which delegated realization succeeds. Alignment begins from the complementary fact that neither adequate encoding nor fulfillment is assured: which obligations should remain governed when realization fails?

| Factor | The Alignment question |
|---|---|
| *P(E \| R)* | Is the obligation represented clearly enough to be encoded as intended? |
| *P(F \| E, R)* | Which obligations need independent evaluation rather than reliance on the producer’s interpretation and implementation? |

Alignment adds a surrounding engineering question: what should the harness and engineering environment do with that evidence? Constraints, sensors, validators, and gates can prevent, observe, evaluate, or control consequences.

Improving either factor can make faithful production more likely. Alignment selects obligations that must remain protected when production fails, and backs them with mechanisms that do not depend on the producing reasoner getting them right. Modeling can improve the probability of satisfactory realization. Alignment asks what an unacceptable realization is allowed to cause. The engineering question is which obligations merit that treatment and where the evidence needed to decide them exists.

## Check it where it can be decided

Once an obligation should be checked independently, the next question is where. Consider the familiar progression: edit → commit → push → merge → deploy → runtime. Different checks attach to different points. Why not run every check as early as possible? Because some properties do not yet exist in a form that can be decided.

This gives us a placement rule: check an obligation at the earliest boundary where you can actually decide it. Earlier checks usually make failures cheaper to repair, but a check cannot establish an obligation before the required evidence exists. The boundary follows the property.

Modeling asks for the reduction in which the property becomes answerable. Alignment asks for the boundary at which the obligation becomes decidable.

## Agreement is not correctness

Alignment requires an obligation against which the work can be wrong. Correspondence asks whether two representations agree; conformance asks whether an artifact satisfies an independent obligation; acceptance asks whether the receiving environment accepts it. Evidence for one does not establish the others. A model derived perfectly from an implementation can correspond to that implementation while both violate the requirement that matters.

## Four roles

Once the obligation and its boundary are known, we can ask what the environment should do. Four roles are useful:

- **Constraint** — narrows what may happen.
- **Sensor** — observes what happened and produces evidence.
- **Validator** — evaluates evidence against an obligation.
- **Gate** — controls whether work may cross a boundary.

These are roles, not four separate tools or four sequential stages. A CI test can sense behavior, validate the result, and gate the build; a narrow interface can constrain available actions while also producing evidence about their use.

For a given obligation, first ask whether an invalid state can be excluded cheaply and reliably. If so, prefer a constraint. Otherwise, produce evidence: observe what happened, evaluate it against the obligation, and decide whether the verdict should control admission. Some properties cannot be excluded locally because they emerge only across actions, in the assembled system, or at runtime.

The mechanism follows the property. A type, architectural check, model checker, human review, and deployment test answer different engineering questions; they are not simply stronger and weaker versions of the same control.

## When failures become controls

A failure can expose a missing obligation or weak control. When the same judgment will matter again, engineers can change the environment: a recurring review question becomes a validator, a convention becomes a constraint, or a previously advisory check is connected to a gate. MAGE calls this governance conversion. The point is not to mechanize every judgment, but to preserve recurring engineering knowledge when it can be represented and evaluated reliably.

## From engineering knowledge to engineering control

The three units now fit together. Agents asked how engineers delegate realization without delegating responsibility: BOUND → EQUIP → AUTHORIZE → VERIFY. Modeling asked how engineers make consequential engineering knowledge explicit while leaving irrelevant choices free. Alignment asks how that knowledge should govern delegated work: state the obligation, check it where it can be decided, choose an appropriate mechanism, and determine what happens when the check fails.

Failures reveal what the environment does not yet know, see, evaluate, or enforce, and recurring judgments can sometimes be converted into durable control. The next unit, Failure-Aware Engineering, asks how to make that learning systematic.

Carry forward three decisions: what must be true, where can it be decided, and what should happen when it is false? Together they turn engineering obligations into a designed control system without assuming that every judgment belongs in an automated gate.
