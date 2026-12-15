<!-- GENERATED from book/latex/sources/part4/00-part-intro.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

<!-- part-foreshadows: govern-the-environment, alignment-principle, failures-become-machinery -->

<!-- principlebox -->

<!-- box-family: canonical -->

<!-- index-def: alignment-principle -->

> ### Key Ideas {#alignment-principle}
>
> Engineering models can express requirements without ensuring that an implementation satisfies them. Instructions and feedback may guide an agent toward acceptable behavior, but important requirements should not depend solely on the agent interpreting them correctly. Engineers can establish mechanisms that restrict actions, obtain evidence, and determine whether work may proceed. The semantics of an engineering model affect how much of this machinery can be derived mechanically. These mechanisms must be placed where the relevant requirements can be evaluated and enforced.
>
> *Alignment Principle. Make selected engineering requirements enforceable through constraints that restrict actions or states, sensors that produce evidence, and gates that evaluate evidence and control whether work may proceed.*

{{chapter:modeling}} showed how engineering models make consequential knowledge and intent explicit. But an agent can produce an implementation that violates a correctly stated model. Consider our billing-service example. We ask an agent to add a reporting feature using billing data. The architectural model requires `Reporting` to access `BillingDB` through `BillingAPI`, where access-control and consistency rules can be applied. The agent instead connects directly to the database. The report may display the expected values while bypassing those rules. Repeating the requirement in the prompt may help, but it leaves the requirement dependent on another interpretation of the instruction.

How could we prevent the agent from making this mistake, or at least prevent the resulting change from being accepted? Alignment addresses this problem. We can restrict the operations available to the agent, obtain evidence about its work, and make acceptance depend on that evidence. [ref:engineer-agent-interaction] places Alignment alongside Modeling in the engineer’s interaction with agents.

The engineer must decide which requirements warrant enforcement, what evidence is adequate, and which implementation choices should remain open. In making these decisions, we can draw on familiar practices such as architectural conformance checking, software testing, permissions, and system-safety engineering [cite: murphy1995reflexion;sangal2005dependency;passos2010conformance;leveson2011].

<!-- label: engineer-agent-interaction -->
<!-- figure: assets/engineer-agent-interaction.svg | *Engineer–agent interaction through Modeling and Alignment.* Engineers communicate intent and knowledge through natural language, specifications, and models; delegated realization returns evidence through review, testing, and analysis. The channels are complementary rather than sequential. Modeling makes selected engineering knowledge available to guide realization; Alignment evaluates the resulting work against engineering requirements and governs which actions or results may proceed. -->

<!-- print-keep-with-next: 8 -->

We begin with the requirements expressed in the engineering models of {{chapter:modeling}} and examine what it means to enforce them ([ref:chapter:4.1-from-engineering-models-to-enforcement]). [ref:chapter:4.2-governance-mechanisms] develops a repertoire of governance mechanisms and considers how to choose among them while preserving engineering freedom. [ref:chapter:4.3-where-obligations-can-be-enforced] examines where these mechanisms should act. As engineers learn more about their systems, they can add to and revise the machinery governing their work ([ref:chapter:4.4-governance-conversion]). Finally, [ref:chapter:4.5-when-guardrails-collide] examines how to model and maintain that machinery as a system in its own right.
