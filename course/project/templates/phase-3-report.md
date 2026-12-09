# Phase 3 Report Template

# 1. Delivered Increment

***Team work - complete Sections 1-5 and 7-9 within your team.***

***1.1 Increment description (4-6 sentences + one entry per requirement):*** *Describe the coherent increment your team delivered. Name the user-visible capabilities, the users who benefit, and the regulatory obligation it supports. Then add one entry for every requirement you worked on in this phase, with its delivery status and the acceptance criteria that demonstrate it.*

*Optional: if your system models capability/requirement status internally (e.g., in a database table), you're welcome to generate this section directly from that data instead of writing it by hand. Just make sure each entry still follows the structure below.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Delivered capability: [what a user can now do through the common interface]</em></p>
<p><em>Users/stakeholders: [who benefits] Regulatory provision(s): [citation]</em></p>
<p><em>REQ-.. - [short name] │ Status: [complete / partial] │ Demonstrated by: [AC-..]</em></p>
<p><em>If partial: [what is still missing]</em></p>
<p><em>[Repeat for every requirement worked on in this phase.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***1.2 Comparison with the Phase 2 plan (3-4 sentences):** Compare what you delivered with the Phase 3 milestone in Phase 2, Section 6.1. State which planned items were delivered, and which were not. Instructor-required scope changes are rare — note them with their date if they occurred. A pod may not unilaterally reduce shared scope because one team fell behind; if your pod believes a shared requirement needs to change, both teams must agree and get instructor sign-off before recording it here.*

| *Type your answers here...* |
|-----------------------------|

# 2. Deployment and Operation

***Complete within your team.***

***2.1 Deployed web service (3-4 sentences):*** *Explain where and how the service is deployed (hosting platform, region, runtime), how the deployed version maps to a tag or commit in your repository, and how a new version is released. State whether the service is always on. If it is not, explain why and when it is unavailable. Note any costs, rate limits or usage restrictions podmates and graders must respect.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Health or status endpoint: [full URL]</em></p>
<p><em>Type your answers here...</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***2.2 Registry and team documentation:** Confirm that the class registry of deployed services (https://docs.google.com/spreadsheets/d/1bTCN3IdCcOPDYIAh7nG7WKNnv9WaAfbdkWfnnK97HL4/edit?gid=508969597#gid=508969597) and your team's project documentation were updated in this phase. The registry entry must identify the deployed web service and the automated test runner. The team documentation must describe the system as delivered, including relevant models, interfaces, functionality and known limitations.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Registry entry: [location] │ Updated on: [date]</em></p>
<p><em>Team documentation: [location] │ Updated on: [date]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***2.3 Operational experience supported by Observability evidence (3-5 sentences):** Report how your Phase 2 plan (Section 7.3) played out in practice. Explain how persistent data is stored and reset, how secrets and credentials are managed, and which logs or metrics you use to detect failures. Include one short excerpt (log lines, dashboard screenshot or metric) showing that these signals exist in the deployed system.*

| *Type your answers here...* |
|-----------------------------|

# 3. Implementation and Interface Conformance

***Team work - complete within your team.***

***3.1 Operation status (one entry per operation + 2-3 sentences):** List every operation in the pod’s common interface contract (Phase 2, Section 5.1), not only the ones you implemented. For each, state whether your deployed service implements it and whether its success and error responses conform to the contract. Then explain, in 2-3 sentences, how the new functionality integrates with the existing system: which components changed and how requests flow through them.*

*Tip: you will be asked to report this table again in the next phases. Consider having your test suite emit it directly (e.g., a script that runs your contract tests and prints the method/path, implemented status, and conformance) instead of filling it in by hand each time.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>[METHOD /path] │ Requirement(s): [REQ-..] │ Implemented: [yes / partial / no]</em></p>
<p><em>Success responses conform: [yes / no + difference] │ Error responses conform: [yes / no + difference]</em></p>
<p><em>[Repeat for every operation in the common contract.]</em></p>
<p><em>Integration: [components changed and how requests flow through them]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***3.2 Contract changes and pod communication (2-4 sentences):** State whether your pod's common interface contract (Phase 2, Section 5.1) changed during this phase. For each change, give the new version, what changed, why, and when and how the pod agreed to it. If your implementation intentionally deviates from the contract, identify the deviation and the plan to resolve it. If nothing changed, state that explicitly.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Contract version at delivery: [version]</em></p>
<p><em>Changes since Phase 2: [change and reason, or none]</em></p>
<p><em>Pod agreement: [date and channel]</em></p>
<p><em>Intentional deviations and resolution plan: [deviation/plan, or none]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 4. Automated Validation

***Team work - complete within your team.***

***4.1 Test runner and execution instructions:** Since you've been given an OpenAPI spec for the common interface contract, you do not need to write instructions for building or running your own test suite. Instead, confirm that your deployed service is reachable and conforms to that spec.*

| *Type your answers here...* |
|-----------------------------|

***4.2 Tests for new functionality (one entry per AC + 2-3 sentences):** Map each acceptance criterion addressed in this phase to the automated tests that check it. Include at least one failure-path test for each core operation delivered. Then explain, in 2-3 sentences, how the expected outputs (test oracles) were established and why you trust them.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>AC-.. │ Requirement(s): [REQ-..]</em></p>
<p><em>Test(s): [test names or IDs] │ Type: [success / failure / boundary] │ Automated: [yes / no + reason]</em></p>
<p><em>[Repeat for every AC addressed in this phase.]</em></p>
<p><em>Oracles: [how expected outputs were established and why they are trustworthy]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.3 Regression and static checks (3-4 sentences):*** *Explain how you prevent regressions in functionality that already existed (e.g., re-running prior automated tests in CI, contract tests across phases).*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>CI run: [link]</em></p>
<p><em>Type your answers here...</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.4 Static checks (2-3 sentences)***: *Identify the static checks you run (linting, type checking, security or dependency scanning, contract validation) and when they run (pre-commit, CI on pull request, before deployment). Link to a recent CI run. If these haven't changed since the last phase, state that explicitly instead of repeating the same answer.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>CI run: [link]</em></p>
<p><em>Type your answers here...</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.5 Test results against the deployed system:** Report the results of running your full suite against your own deployed service, at the version on the cover page. Explain each failing test: its cause, whether it is a defect in the system, the test or the specification, and the plan to resolve it.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Run date/time: […] │ Version tested: [tag/SHA]</em></p>
<p><em>Tests run: [#] │ Passed: [#] │ Failed: [#] │ Skipped: [#]</em></p>
<p><em>Failure: [test] │ Classification: [system / test / specification] │ Cause: […] │ Plan: [fix and target phase]</em></p>
<p><em>[Repeat for every failure, or write “all tests passed”.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 5. Updated System Models

***Team work - complete within your team.***

***5.1 Model updates:** Update the models from Phase 2 (Sections 3.2 and 7.1) to reflect the system as it was actually delivered, rather than as it was originally planned. For each model, record whether it changed and why, and insert the current version. Because LLM-assisted drawing is permitted, models are held to a high standard: consistent notation, labeled elements and relationships, and no components that do not exist in the implementation.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>[Model name and type] │ Changed: [yes / no] │ What changed and why: […] │ Location: [file/page]</em></p>
<p><em>[Repeat for every Phase 2 model.]</em></p>
<p><em>Insert updated diagram(s) here, or identify the attached artifact and the pages/sections to review.</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***5.2 Model-implementation consistency (3-4 sentences):** Explain how you checked that the models match the implementation (e.g., generated from code, reviewed against the contract, walked through by a teammate). Identify at least one place where the implementation diverged from a Phase 2 model and state which one you corrected: the model or the code.*

| *Type your answers here...* |
|-----------------------------|

# 6. Pod Cross-Team Readiness

***Pod work - coordinate with the other team in your pod; each team writes its own section.***

***6.1 Cross-team test (2-3 sentences + one entry per direction):** Phase 3 makes your service available for cross-team testing. Before submitting, run your full test suite at least once against each podmate's service, and have at least one podmate run their full suite against yours. In Phase 3, the goal is only to confirm that the common interface works and that you get back well-formed reports. You are not expected to have fixed every mismatch yet. Starting Phase 4, this will be factored into grading. Record the results, what happened when something did not work, and report coverage (code, component, and system-model coverage) for each direction.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Our tests → [team] service │ Date: […] │ Run/passed: [#/#] │ Main problem and owner: […, or none]</em></p>
<p><em>[Team] tests → our service │ Date: […] │ Run/passed: [#/#] │ Main problem and owner: […, or none]</em></p>
<p><em>Type your answers here...</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***6.2 Specification issues discovered (3-4 sentences):** Implementation and cross-testing may expose ambiguities in the shared specification. Identify at least one requirement, acceptance criterion or interface detail that teams interpreted differently or found underspecified. Explain its effect and the pod’s plan to resolve it. Keep the common specification up to date.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Issue: [REQ/AC/operation affected and the ambiguity]</em></p>
<p><em>Effect: [how implementations or tests diverged]</em></p>
<p><em>Pod decision or plan: [decision and date, or plan and deadline]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 7. Status, Limitations and next phase Adjustments

***Team work - complete within your team.***

***7.1 What changed and what remains incomplete (3-5 bullets each):** Summarize what changed in the system since Phase 2, then list what remains incomplete from the pod’s planned scope. Use REQ and AC identifiers.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Changed since Phase 2: [changes, with REQ/AC identifiers]</em></p>
<p><em>Remaining incomplete: [scope items, with REQ/AC identifiers]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***7.2 Known limitations and defects:** List known limitations and defects of the deployed system that podmates or users could encounter: unsupported inputs, performance limits, missing error handling, security gaps or failing tests. A limitation you disclose here is less costly than one a podmate discovers.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>LIM-01 │ [limitation or defect] │ Affects: [REQ/operation] │ Severity: [high / medium / low]</em></p>
<p><em>Workaround for podmates: […, or none] │ Target phase: [4 / 5 / 6]</em></p>
<p><em>[Repeat with LIM-02, LIM-03, and so on.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***7.3 Adjustments to next phase milestone (3-4 sentences):** Based on what you learned, state whether the Phase 4 milestone (Phase 2, Section 6.2) still holds. Describe any change to its capability, sequencing or risks, and whether it requires pod agreement. Update your priority risks from Phase 2, Section 9.1: which were reduced, which remain, and any new risk.*

| *Type your answers here...* |
|-----------------------------|

# 8. GenAI Use in This Phase

***Team work - complete within your team.***

***8.1 Actual GenAI use:** complete within your team. Compare actual GenAI use in this phase with your Phase 2 plan (Section 8.2). Answer each item below (3-4 sentences per teammate).*

*Tools and delegation: State the GenAI tools used and the work delegated (code, tests, models, documentation).*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Team member 1: …</em></p>
<p><em>Team member 2: …</em></p>
<p><em>[Repeat for every team member.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

*Verification: Explain how outputs were verified before being merged or submitted.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Team member 1: …</em></p>
<p><em>Team member 2: …</em></p>
<p><em>[Repeat for every team member.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

*Correction example: Give one concrete example where GenAI output was wrong or needed correction, and how you caught it.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Team member 1: …</em></p>
<p><em>Team member 2: …</em></p>
<p><em>[Repeat for every team member.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

*\
Agentic principles: Discuss the extent to which you adhered to the principles of agentic software engineering described in the course, or deviated (honesty please!).*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Team member 1: …</em></p>
<p><em>Team member 2: …</em></p>
<p><em>[Repeat for every team member.]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

*\*

# 9. References

*Cite sources as appropriate; we expect this would be 5–8 distinct, relevant sources for typical teams. Number sources in the order they first appear in your report, and reuse the same number whenever you cite that source again. Technical documentation for the frameworks, platforms and services you actually used is expected in this phase.*

*Place citations immediately after the supported claim and identify a section or provision when needed:*

- *Regulatory claim: “The obligation includes documenting product components \[1, Annex I, Part II(1)\].”*

- *Platform behavior: “The hosting service restarts idle containers after 15 minutes \[3, Section 4.2\].”*

*Format each reference as follows:*

***\[Number\] Author or issuing organization. “Title.” Publication date or version, if available. URL. Accessed: YYYY-MM-DD.***

*Example:*

*\[1\] European Parliament and Council of the European Union. “Regulation (EU) 2024/2847 (Cyber Resilience Act).” October 23, 2024. https://eur-lex.europa.eu/eli/reg/2024/2847/oj. Accessed: 2026-09-08.*

| *Type your answers here…* |
|---------------------------|
