# Phase 2 Report Template

# <u>Within Your Pod</u>

# 1. Common Problem Selection

***Shared work - complete Sections 1-6 with your pod.***

*Phase 2 establishes a shared specification that each team can independently implement and test. Each team submits its own report: use the same agreed content for Sections 1-6, then complete Sections 7-9 independently. Include sources in Section 10. Reuse and refine Phase 1 findings where relevant.*

***1.1 Selected problem (3-4 sentences):** Identify the users, the task they need to accomplish, and the limitation in the current approaches. Explain how software could improve the outcome and connect the problem to specific regulatory obligations. Cite the relevant provisions.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>[Stakeholder] needs to [required outcome], because [regulatory connection].</em></p>
<p><em>Today, [current approach and limitation]. Our common system will [improvement], with success observable through [result].</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***1.2 Selection rationale (3-5 sentences):** Name the Phase 1 alternatives considered and explain why the pod selected or combined these ideas. Explain why the problem involves meaningful engineering work, fits the semester, and permits independent implementations whose outputs can be compared.*

| *Type your answers here...* |
|-----------------------------|

***1.3 Pod agreement:** Record the meeting date, participating teams and representatives, and the agreed specification version or date. State any remaining disagreement that affects the common scope or testing behavior and how the pod will resolve it. If no disagreement remains, state that.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Meeting date: [date] Participating teams and representatives: [names]</em></p>
<p><em>Shared specification version/date: [version]</em></p>
<p><em>Remaining issue and resolution plan: [issue/plan, or none]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 2. Common Scope and Cost Estimate

***Shared work - complete with your pod.***

***2.1 System boundary:** Insert a context or boundary diagram showing the common system, users, external systems, and the main information exchanged across the boundary. Label responsibilities retained by people or external services. Use any clear notation; identify assumptions the diagram relies on.*

| *Insert the boundary diagram here.* |
|-------------------------------------|

***2.2 Included and excluded scope (3-5 bullets each):** State the capabilities every team will implement and the capabilities explicitly **<u>excluded</u>**. Identify limits on supported data, users, formats, or operating conditions where they constrain the project. Reference the regulatory obligations the included capabilities support.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Included: [capabilities and limits; supported regulatory obligations]</em></p>
<p><em>Excluded: [capabilities outside the common scope]</em></p>
<p><em>Operating assumptions: [data availability, external services, or environment]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***2.3 Cost and feasibility estimate:** Estimate the cost (number of person-hours) for each team to deliver this scope through Phase 6. Break the estimate into major work areas; include design, implementation, integration, validation, and deployment. State the available GenAI tools or licenses, expected use, and how they affect the estimate. Use ranges where uncertain; explain differences between teams.*

| *Type your answers here...* |
|-----------------------------|

# 3. Common Specification

***Shared work - complete with your pod.***

***3.1 Requirements:** List every consequential requirement that each implementation must satisfy. Assign stable identifiers (REQ-01, REQ-02, and so on) and reuse them in later sections. Write each requirement as an observable behavior or a checkable constraint, including applicable conditions. Cite its regulatory source or explain the stakeholder need it addresses.*

*Be careful about scope. If there are only a few requirements, you are likely missing important capability. If your list is too long, each requirement may be too narrowly written, or your spec may be too ambitious for a semester project. Cover the main successful behavior, invalid inputs and failures, important data or state, and applicable security, regulatory, and quality requirements. State measurable limits where needed. Identify categories that do not apply and explain why. Interface details may be defined once in Section 5 and referenced here.*

***Wording:** Choose a pattern that fits. The examples below are optional. (Eg. For state-dependent behavior, use “While \[state\], the system shall \[response\].”) See the EARS resource for other patterns: [<u>https://alistairmavin.com/ears/</u>](https://alistairmavin.com/ears/)*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>REQ-01 - [short name]</em></p>
<p><em>When [condition/input], the system shall [observable behavior or constraint].</em></p>
<p><em>Source or rationale: [regulatory provision or stakeholder need]</em></p>
<p><em>REQ-02 - [short name]</em></p>
<p><em>When [condition/input], the system shall [observable behavior or constraint].</em></p>
<p><em>Source or rationale: [regulatory provision or stakeholder need]</em></p>
<p><em>...</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***3.2 Behavioral and information models:** Provide models precise enough to guide independent implementations. Show the main behavior, important data or state, and relevant failure paths. Suitable models include workflows, state machines, schemas, invariants, or structured examples. Use the views your system needs; do not reproduce the same information in multiple forms. Beside each model, list the requirement identifiers from Section 3.1 that it helps describe or clarify.*

| *Insert model(s) here and identify the attached artifact and the pages/sections to review. Schemas defined in Section 5 may be cross-referenced.* |
|----|

***3.3 Model explanation (4-5 sentences):** Explain how your models fit together, and clarify any relationships or decisions that may not be so obvious when looking at your models. Additionally, explain any assumptions that, if left open, could cause teams to implement different behavior. (Record significant unresolved questions in Section 9.*)

| *Type your answers here...* |
|-----------------------------|

# 4. Acceptance Criteria

***Shared work - complete with your pod.***

***4.1 Requirement coverage:** For every requirement in Section 3, define evidence and a pass/fail rule. Assign acceptance-criterion identifiers (AC-01, AC-02, and so on) and list the requirement identifiers they evaluate. One criterion may cover multiple requirements, and one requirement may need multiple criteria.*

*For each criterion, specify the setup or input, action or check, expected result, and method of evaluation. Include relevant failure or boundary cases. Quantify thresholds and tolerances when they affect acceptance. Identify which checks can run automatically and which require inspection, analysis, or human judgment.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>AC-01 | Requirement(s): [REQ-...]</em></p>
<p><em>Setup/input: [starting state and test data]</em></p>
<p><em>Action or check: [what the evaluator does]</em></p>
<p><em>Pass/fail rule: [expected observable result or threshold]</em></p>
<p><em>Method and evidence: [automated test, analysis, inspection, etc.; resulting artifact]</em></p>
<p><em>[Repeat until every consequential requirement is covered. Use AC-02, AC-03, and so on.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.2 Test data and expected outputs (3-4 sentences):** Explain where representative valid, invalid, and boundary-case data will come from and how the pod will establish trustworthy expected outputs. Explain how the evaluation will remain repeatable if external services, changing datasets, or nondeterministic AI behavior are involved.*

| *Type your answers here...* |
|-----------------------------|

***4.3 Independent evaluation (2-3 sentences):** Explain which criteria another team can evaluate through the common web service interface (which we will define in section 5) without knowing your internal design. For criteria requiring other forms of evidence, identify the artifact and how it will be checked. A credible evaluation plan is required here; completed tests and results are not yet required.*

| *Type your answers here...* |
|-----------------------------|

# 5. Cross-Team Testing Interface

***Shared work - complete with your pod.***

*Define the common web-service interface that every team will provide. Automated tests must be able to send requests to any team's deployed service and check the observable results. A network-accessible implementation is required beginning with Phase 3.*

***5.1 Interface contract:** Provide an OpenAPI document or an equivalent structured HTTP specification covering every operation needed for cross-team testing. For each operation, state its purpose and related requirement identifiers, HTTP method and path, request format, successful response, and error responses with status codes. Define relevant state changes and behavior needed to interpret results.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Contract filename or attachment: [name and version]</em></p>
<p><em>Operation: [purpose] | Requirement(s): [REQ-...]</em></p>
<p><em>Method and path: [HTTP method /path]</em></p>
<p><em>Request: [headers, parameters/body, and schema reference]</em></p>
<p><em>Success: [status code, response schema, and observable state changes]</em></p>
<p><em>Errors: [condition, status code, and response schema]</em></p>
<p><em>[Repeat for all required operations, or supply equivalent detail in the attached contract.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***5.2 Data schemas and examples:** Define the fields, types, required/optional status, and allowed values or constraints for the inputs and outputs. Specify units and formats where relevant. Include at least one valid request/response example for each core operation and one invalid-input example with its expected error. Cross-reference definitions in the contract rather than duplicating them.*

| *Insert schema definitions and examples here, or identify their exact locations in the attached contract.* |
|----|

***5.3 Repeatable test setup (3-5 sentences):** Explain how tests initialize or reset data, obtain any required authentication, and run against a selected team's base URL. Identify any shared fixtures, external-service assumptions, or ordering constraints. If the service is stateless or needs no authentication/reset, explicitly say so. Keep internal architectures and implementation technologies independent.*

| *Type your answers here...* |
|-----------------------------|

# 6. Milestones for Phases 3-5

***Shared work - complete with your pod.***

*For each phase, identify the capability to deliver, artifacts to produce or update, uncertainty to reduce, demonstration of completion, and automated validation to add. Use requirement and acceptance-criterion identifiers. Each milestone should produce a deployable, testable increment. The instructors will review the plan and may require scope or sequencing changes.*

***6.1 Phase 3:** Complete each field with a short statement.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Capability and requirement(s): [what will work]</em></p>
<p><em>Artifacts: [implementation, models, interface, documentation, etc.]</em></p>
<p><em>Risk or uncertainty addressed: [mitigation explanation]</em></p>
<p><em>Completion demonstration: [observable result and AC identifiers]</em></p>
<p><em>Automated validation: [baseline checks and relevant regression tests]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***6.2 Phase 4:** Complete each field with a short statement.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Capability and requirement(s): [what will work]</em></p>
<p><em>Artifacts: [implementation, models, interface, documentation, etc.]</em></p>
<p><em>Risk or uncertainty addressed: [issue]</em></p>
<p><em>Completion demonstration: [observable result and AC identifiers]</em></p>
<p><em>Automated validation: [new checks and relevant regression tests]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***6.3 Phase 5:** Complete each field with a short statement.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Capability and requirement(s): [what will work]</em></p>
<p><em>Artifacts: [implementation, models, interface, documentation, etc.]</em></p>
<p><em>Risk or uncertainty addressed: [issue]</em></p>
<p><em>Completion demonstration: [observable result and AC identifiers]</em></p>
<p><em>Automated validation: [new checks and relevant regression tests]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***6.4 Sequencing rationale (4-5 sentences):** Explain why this order is feasible and how early milestones reduce risks or establish dependencies for later work. Identify any scope reduction the pod would make if progress falls behind.*

| *Type your answers here...* |
|-----------------------------|

# <u>Within Your Team</u>

*Describe your team’s current thinking, explain why the approaches you are considering seem promising, and identify what remains uncertain. Final architecture, technology selections, and detailed implementation plans are not expected at this stage. Where you have not reached a decision, explain what you need to investigate. As you and your team work through these sections, you may need to update the pod / shared decisions above.*

# 7. Team System Design

***Individual team work - complete Sections 7-9 within your team.***

***7.1 Architecture and data flow:** Provide a rough sketch showing your team’s current idea of how the system could work. Label the main parts, show how information might move between them, and indicate where requests through the pod’s common web-service interface would enter the system. Add a brief explanation of the approach and identify anything still undecided. A clearly labeled diagram is sufficient..*

| *Upload your team's design diagram(s) here. Use clear labels; formal UML notation is optional.* |
|----|

***7.2 Design decisions (two decisions, 3-4 sentences each):** For each consequential design decision, state your choice, an alternative considered, and the tradeoff that led to your choice. Reference the requirement or quality attribute affected. Your initial design may evolve as you learn.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Decision 1: [choice, alternative, and rationale]</em></p>
<p><em>Decision 2: [choice, alternative, and rationale]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***7.3 Operation and observability (3-5 sentences):** Explain how your team plans to deploy and run the web service, manage persistent data and required secrets/access, and detect failures. Identify the logs, metrics, or other signals needed to diagnose incorrect behavior. If the system stores no persistent data, state that.*

| *Type your answers here...* |
|-----------------------------|

***7.4 Validation strategy (3-4 sentences):** Describe a small prototype, experiment, or test your team could try first to validate its components and integrated system against Section 4. Identify the static checks, dynamic tests, or other analyses appropriate to the design and when they will run. Explain how failures will be investigated and regressions prevented.*

| *Type your answers here...* |
|-----------------------------|

# 8. Build Buy and Reuse

***Individual team work - complete within your team.***

*Identify at least one major capability (a capability or dependency such that its failure or replacement would affect the outcome of a requirement, security, cross-team testing, delivery effort, or schedule), and explain how your team will obtain each of them.*

*Consider building it, using a library/framework, integrating an existing system, using a hosted service, or delegating suitable work to a GenAI service. Refer to Phase 1 research where it applies.*

***8.1 Capability decisions:** For each major capability or dependency, identify the selected approach and candidate tool/service, explain why it fits, and describe the integration work your team must do. Address the cost, licensing, security, reliability, and maintenance implications that matter to the decision. Cite technical documentation or other supporting evidence.*

| *Type your answers here...* |
|-----------------------------|

***8.2 GenAI use (3-4 sentences):** State how your team expects to use GenAI during engineering and whether AI is part of the running system. Identify available tools/licenses, work delegated, and how outputs will be checked. Describe any effect on data handling, cost, or reliability. If you do not plan to use GenAI for a category, state that.*

| *Type your answers here...* |
|-----------------------------|

# 9. Major Risks and Investigation Plan

***Individual team work - complete within your team.***

*Identify the uncertainties most likely to prevent successful delivery. Consider technical feasibility, regulatory ambiguity, integration, security/privacy, AI reliability, performance, test data, validation, and external dependencies.*

***9.1 Priority risks:** Describe two major risks, ordered by priority. For each, state the uncertainty , the effect if your team’s assumptions are wrong, and a concrete investigation proposal. Identify who will investigate, when it must be resolved, and the evidence that would support a decision. Link to a milestone in Section 6 and include a fallback if the risk cannot be reduced.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Risk 1: [uncertainty and priority rationale]</em></p>
<p><em>Consequence: [effect on scope, quality, cost, or schedule]</em></p>
<p><em>Investigation and decision evidence: [action and result needed]</em></p>
<p><em>Owner and timing: [team member; date/milestone]</em></p>
<p><em>Fallback: [scope change or alternative]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Risk 2: [uncertainty and priority rationale]</em></p>
<p><em>Consequence: [effect on scope, quality, cost, or schedule]</em></p>
<p><em>Investigation and decision evidence: [action and result needed]</em></p>
<p><em>Owner and timing: [team member; date/milestone]</em></p>
<p><em>Fallback: [scope change or alternative]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***9.2 Risks requiring pod agreement (2-3 sentences):** From Section 9.1, identify the risks that could require a change to the shared scope, requirements, acceptance criteria, or interface. Explain what the pod needs to decide and when. If none is currently identified, state that. Keep the common specification consistent when decisions change.*

| *Type your answers here...* |
|-----------------------------|

# 10. References

*Include 5–8 distinct, relevant sources. Number sources in the order they first appear in your report, and reuse the same number whenever you cite that source again.*

*Place citations immediately after the supported claim and identify a section or provision when needed:*

- *Regulatory claim: “The obligation includes documenting product components \[1, Annex I, Part II(1)\].”*

- *Interface description: “OpenAPI provides a structured description of an HTTP API \[1\].”*

- *Protocol behavior: “A 400 response indicates a perceived client error \[2, Section 15.5.1\].”*

*Format each reference as follows:*

> ***\[Number\] Author or issuing organization. “Title.” Publication date or version, if available. URL. Accessed: YYYY-MM-DD.***

*Example:*

> *\[1\] European Parliament and Council of the European Union. “Regulation (EU) 2024/2847 (Cyber Resilience Act).” October 23, 2024.* *[<u>https://eur-lex.europa.eu/eli/reg/2024/2847/oj</u>](https://eur-lex.europa.eu/eli/reg/2024/2847/oj). Accessed: 2026-09-08.*

| *Type your answers here…* |
|---------------------------|
