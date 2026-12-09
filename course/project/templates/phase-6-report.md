# Phase 6 Report Template

# 1. Final delivery and limitations

***Team work - complete Sections 1-5 and 7-11 within your team.***

***1.1 Complete-system summary (4–6 sentences overview + one entry per requirement):*** *What does the final system deliver? Describe its intended users and core workflows. Identify the final release and shared specification version. Map every requirement in the final shared specification to its delivery status and supporting implementation or validation evidence; use stable requirement IDs.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>System purpose, users, and workflows: [Answer]</em></p>
<p><em>Release and specification versions: [Answer]</em></p>
<p><em>Requirement ID → delivered / partial / missing → implementation or validation reference: [Repeat for each requirement]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***1.2 Final scope, deviations, and known limitations (short comparison + one entry per gap):*** *Compare the final delivery with your Phase 2 plan. Identify incomplete work, known limitations, and deviations from the shared specification. For each gap, give its requirement or workflow, user impact, and current workaround or remaining corrective work. Identify any scope changes your team reported and distinguish them from work that remains incomplete. If no gaps are known, state that explicitly and identify the evidence and coverage limits behind that conclusion.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Planned versus delivered scope: [Answer]</em></p>
<p><em>Scope changes reported since Phase 2, if any: [Answer]</em></p>
<p><em>Gap → affected requirement/workflow → user impact → workaround or remaining work: [Repeat]</em></p>
<p><em>Basis and coverage limits for any “no known gaps” conclusion: [Answer, if applicable]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 2. Final models and engineering documentation

***Team work - complete within your team.***

***2.1 Completed specification and system models (artifact index + 3–5 sentences):*** *Provide the final shared specification and models appropriate to your system, including its architecture, deployment topology, and component dependencies. Include interface, data, and behavior models where relevant. Identify each artifact's location, version, and purpose. Explain how you aligned or otherwise checked the models against the final implementation and identify remaining mismatches or explicitly report none. Attach readable exports of any diagrams that are not directly viewable at their referenced locations.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Artifact → location/version → purpose: [Repeat]</em></p>
<p><em>Consistency check and supporting references: [Answer]</em></p>
<p><em>Remaining mismatches, or none: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***2.2 Completed design and engineering records (artifact index + short closure statement):** Identify the final design documentation, engineering decision records, and build/deployment/maintenance/operations instructions and runbooks appropriate to the project. At minimum, the documentation should explain how to deploy the system and monitor its health, including customer-facing metrics and internal metrics that afford interpretability. State w hat each document covers and ensure that it reflects the final system. Explain what changed since Phase 5, or why no change was needed. Identify unresolved technical debt and its consequence for future maintenance, or explain the basis for reporting none.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Document → location → coverage: [Repeat]</em></p>
<p><em>Updates since Phase 5, or reason none were needed: [Answer]</em></p>
<p><em>Remaining technical debt → maintenance consequence, or basis for none: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 3. Implementation and interface conformance

***Team work - complete within your team.***

***3.1 Final implementation traceability (one entry per core operation + short explanation):** Where is the final implementation, and how does it realize the pod specification? Provide the source/release location and map each core operation to its implementing modules and requirement IDs. Identify the major dependencies and relevant versions. Reference the existing engineering record for one consequential design choice. Briefly describe any changes to that decision in the final implementation, or state that it remains unchanged.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Source / release: [Answer]</em></p>
<p><em>Core operation → requirement IDs → implementing modules: [Repeat]</em></p>
<p><em>Major dependencies / versions or lockfile reference: [Answer]</em></p>
<p><em>Design choice → engineering record → changes in the final implementation, or unchanged: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***3.2 Interface conformance (one entry per specified operation):*** *Identify the final shared interface contract, such as the OpenAPI specification. For each operation, report conformance of inputs, outputs, status/error behavior, and relevant state effects. Link the checks supporting that report and identify discrepancies or unverified behavior. Cross-reference limitations in 1.2 and validation evidence in Q4 rather than duplicating them.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Shared interface contract / version: [Answer]</em></p>
<p><em>Operation → input/output conformance → status/error behavior → state effects → check/evidence → discrepancy or unverified behavior: [Repeat]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 4. Automated validation

***Team work - complete within your team.***

***4.1 Automated test runner and execution instructions (execution recipe):** Provide the location and version of the automated test runner. The automated test runner must conform to the requirements in the [<u>student-facing specification</u>](https://docs.google.com/document/d/1gfsbGC6oMAOlAW9uCDsIZptCUECsBxBU/edit#heading=h.rs1k1cvi6prm), including the required output format. Give prerequisites and exact setup and execution commands sufficient for another team or grader to run it. Explain how to target a different service URL, prepare/reset required test data, and locate and interpret the results. Identify the required configuration variable names. If credentials are required, explain how graders can obtain test access through course-approved private channel. Do not include secret values in the report or repository. If no credentials are required, state this explicitly.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Runner location / version: [Answer]</em></p>
<p><em>Prerequisites, setup commands, and procedure for obtaining test access if required: [Answer]</em></p>
<p><em>Run command and target-URL configuration: [Answer]</em></p>
<p><em>Data preparation/reset, results interpretation, and conformance to the required output format: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.2 Final functional and system validation (one entry per acceptance criterion + run summary):*** *Map every acceptance criterion in the final specification to automated tests or an explicit coverage gap. Cover normal behavior and at least one relevant failure path for each core operation. Identify tests that exercise the assembled system. Report final-release execution context, counts of passed/failed/skipped tests, and evidence references. Explain failures, skipped tests, and coverage gaps, including their effect on the conclusions.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Acceptance criterion → test IDs → normal/failure path → test level or system scope → result or gap: [Repeat]</em></p>
<p><em>Release / environment / date / command: [Answer]</em></p>
<p><em>Passed / failed / skipped counts and run evidence: [Answer]</em></p>
<p><em>Failures, skips, and gaps → explanation → effect on conclusions: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.3 Regression validation (2–4 sentences + evidence):*** *Which tests preserve previously delivered behavior? Identify the regression suite and its coverage of earlier phases, report its execution against the final release, and explain any regression failures or relevant coverage gaps. If no failures or gaps were identified, state the basis for that conclusion.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Regression suite / earlier behavior covered: [Answer]</em></p>
<p><em>Final-release run and evidence: [Answer]</em></p>
<p><em>Failures or gaps / conclusion: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.4 Static validation (one entry per check):*** *Identify appropriate static checks used for this implementation, their scope, and their configuration. Report final-release results and explain unresolved findings or analysis limitations. If a check category is not applicable, justify that decision based on the implementation.*

| *Tool/check → scope/configuration → final-release result/evidence → unresolved findings or limitations: \[Repeat\]* |
|----|

# 5. Deployment and resource limits

***Team work - complete within your team.***

***5.1 Final deployment and operation (one deployment record + 3–5 sentences):*** *Provide the deployed service URL, hosting environment, and deployed release. Reference the deployment topology and configuration that identify running components and external dependencies. Explain the normal startup/redeployment procedure and where an operator checks service health and diagnostic information. Cite evidence tying the deployed instance to the reported release.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Service URL / environment / deployed release: [Answer]</em></p>
<p><em>Topology and configuration references: [Answer]</em></p>
<p><em>Startup or redeployment procedure: [Answer or exact documentation section]</em></p>
<p><em>Health and diagnostics / deployment identity evidence: [Answer and references]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***5.2 Resource-limit inventory (one entry per applicable limit):*** *What resource limits apply to this deployment? Explicitly address memory, storage, and cloud time limits. For cloud time limits, report any maximum runtime per request or function and any quota on total runtime hours. Also identify other relevant constraints, such as CPU, concurrency, database connections, API quotas, or bandwidth. For each limit, what is its value in the applicable units, which component does it apply to, and where is it documented? What enforces it, and when does the quota reset, if applicable? Distinguish hard limits from soft quotas, alerts, or budgets. Explain any category marked not applicable; an unknown limit must be labeled unknown rather than unlimited.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Limit ID / resource / affected component: [Answer]</em></p>
<p><em>Limit value and units / scope: [Answer]</em></p>
<p><em>Source: [Provider documentation, plan details, or configuration reference]</em></p>
<p><em>Enforcement and reset period, if applicable: [Mechanism and hard limit / soft quota / alert / budget / unknown]</em></p>
<p><em>Required category not applicable or unresolved: [Category and reason, if applicable]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***5.3 Behavior at each limit and supporting evidence (one entry for every limit in 5.2):*** *When the service reaches this limit, what happens to the next request or operation? Can the service continue under its current configuration? If so, explain how and whether extra charges apply. Describe the expected user-visible response and effects on in-flight work, stored data, and recovery, as applicable.*

*Provide evidence supporting each answer. For measured behavior, give the workload/setup, boundary exercised, observed result, and evidence reference. Distinguish observations from conclusions based on configuration, documentation, or analysis. If a limit was not exercised, explain why, what the available evidence establishes, and what remains unverified. A reduced-limit experiment may be used if you explain its relationship to production.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Limit ID / expected behavior at the boundary: [Answer]</em></p>
<p><em>Can the service continue under its current configuration? [Yes / no / unknown. Explain why and identify any extra charges.]</em></p>
<p><em>User response / in-flight work / stored data / recovery: [Answer or justified non-applicability]</em></p>
<p><em>Evidence type and reference: [Measurement / configuration / documentation / analysis]</em></p>
<p><em>Setup and boundary exercised / observed result: [Answer, or “not exercised” with reason]</em></p>
<p><em>Conclusion and evidence limitations: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 6. Pod cross-testing

***Pod work - coordinate with the other teams in your pod; each team writes its own section. Keep implementations independent.***

***6.1 Shared contract and cross-team execution (pod record + execution matrix):*** *Identify the pod teams and final shared specification version. Report execution of each team's test suite against each independent implementation in the pod. For each suite/service pair, identify suite and service versions, run date, result counts, and evidence. Mark unexecuted pairs explicitly and explain the blocker; do not substitute an intended run for a completed run. Refer to 4.1 for execution instructions.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Pod teams / agreed specification version: [Answer]</em></p>
<p><em>Suite owner/version → service team/release → date → passed/failed/skipped → evidence, or not run and blocker: [Repeat for each pair]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***6.2 Cross-team findings and disposition (one entry per finding + short conclusion):*** *What did cross-testing reveal? For each mismatch, identify the violated contract clause, determine whether it arose from the implementation, test, or specification ambiguity, and report its disposition and retest evidence where a fix is claimed. Summarize remaining interoperability limits. If no mismatches were found, state the coverage supporting that conclusion and its limits.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Finding → contract clause → cause/classification → disposition → retest evidence: [Repeat]</em></p>
<p><em>Remaining interoperability limits / basis and limits of a no-mismatch conclusion: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 7. Reliability: FMEA and fault-tree analysis

***Team work - complete within your team.***

***7.1 Failure mode and effects analysis (FMEA) (scope statement + one entry per component/failure mode):*** *Starting from your final architecture and deployment/dependency models, identify at least three distinct failure modes affecting important components or external dependencies in your core workflows. State the analysis boundary and justify exclusions. For each failure mode, trace its effect on the system, explain detection, and identify an existing or candidate mitigation. Assess severity, occurrence, and detectability qualitatively, explain your judgments, and identify the failure modes you would prioritize. Label uncertainty; numerical risk-priority scores are not required.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Scope / model references / exclusions and rationale: [Answer]</em></p>
<p><em>Component/dependency → failure mode → system/user effect → detection → existing or proposed mitigation: [Repeat for at least three distinct failure modes]</em></p>
<p><em>For each mode: severity / occurrence / detectability → basis or uncertainty: [Answer]</em></p>
<p><em>Priority failure modes and rationale: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***7.2 Fault-tree analysis (FTA) (readable tree + assumptions):** Choose a representative request and define successful completion. Use the top event “The system cannot produce a successful response within N seconds,” with N taken from your system’s latency requirement. If no latency requirement is specified, choose and justify an analysis threshold.*

*Draw a fault tree showing how failures in your actual system could cause this outcome. Use AND/OR gates appropriately and briefly explain the main assumptions, including any recovery mechanisms or shared dependencies that affect the result. Elaborate the tree enough that it is possible for you to answer the next question as well, which asks about gaps in your system.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Representative request and successful completion: [Answer]</em></p>
<p><em>N and its requirement reference or justification: [Answer]</em></p>
<p><em>Fault tree: [Insert figure with descriptive labels]</em></p>
<p><em>Main assumptions, including relevant recovery mechanisms and shared dependencies: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***7.3 Reliability decision and validation (3–5 sentences + references):** Select one inadequately controlled failure path from your fault tree. Propose a mitigation and explain which failure or system effect it addresses. Where relevant, connect it to the corresponding failure mode and effect in your FMEA. Explain the mechanism, assumptions, and relevant tradeoffs. State whether the mitigation is implemented. Describe evidence that would demonstrate its effectiveness; provide results if already evaluated, and label any remaining proposal as untested.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Failure path / failure or system effect addressed / related FMEA failure mode and effect, where relevant: [Answer]</em></p>
<p><em>Mitigation / mechanism / assumptions / tradeoffs: [Answer]</em></p>
<p><em>Implementation status / validation method / results or untested status: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 8. Regulatory compliance case

***Team work - complete within your team.***

***8.1*** ***Regulatory compliance evidence (one entry per established obligation):** Using the regulatory obligations established in Phase 1 and reflected in the shared specification, explain how the final system addresses each obligation. Cite the relevant regulatory provisions. For each obligation, identify the related requirement and describe the controls or design decisions your team implemented to address it. Cite supporting evidence for each claim. Document which obligations are supported, partially supported, or unresolved, and explain remaining gaps and their consequences.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Established obligations / Phase 1 and shared specification references: [Answer]</em></p>
<p><em>Obligation and regulatory provision → requirement → controls or design decisions that address this obligation → evidence → supported / partial / unresolved: [Repeat]</em></p>
<p><em>Remaining gaps and their consequences: [Answer]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 9. Cybersecurity case

***Team work - complete within your team.***

***9.1 Threat model and security controls (scope statement + one entry per relevant threat):** Include or reference an up-to-date data-flow diagram showing external entities, processes, data stores, data flows, and trust boundaries. If it appears in Section 2.1, reference it rather than duplicating it. Here, use the diagram to identify the assets, entry points, and plausible attacker capabilities for your final deployment. Describe concrete threats to those assets, including misuse of exposed interfaces and dependencies where relevant. Map each threat to its security requirement and existing control, or to an explicit control gap. Explain why each control addresses the threat under stated assumptions. Select controls appropriate to your specification and architecture.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Final data-flow diagram: [Insert figure or reference Section 2.1]</em></p>
<p><em>Assets / entry points / trust boundaries / attacker capabilities: [Answer]</em></p>
<p><em>Threat → affected asset and path → security requirement → control or gap → rationale/assumptions: [Repeat]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***9.2 Security evidence and residual risk (one evidence entry per claimed control + conclusion):*** *What evidence supports the cybersecurity case? Map each claimed control to relevant tests, configuration checks, code review, or analysis. Identify the method and its scope, report results, and explain limitations and residual risk. Distinguish implemented and verified controls from proposed or untested controls. For unresolved risks, state their consequences and proposed treatment. Cross-reference Q4, Q5, or Q7 evidence where applicable.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Control → validation method/scope → result/evidence → limitations: [Repeat]</em></p>
<p><em>Unresolved risk → consequence → proposed treatment: [Repeat, or support a no-known-unresolved-risk conclusion]</em></p>
<p><em>Security conclusion: [Supported claims, assumptions, and remaining uncertainty]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 10. GenAI use and verification

***Team work - complete within your team.***

***10.1 Use, oversight, and retained work (brief summary + representative examples):*** *Summarize how your team used GenAI in the final system and engineering artifacts, including work retained from earlier phases. Identify tools/models where known, delegated tasks, affected artifacts, and how the team checked the output. Describe a representative output accepted after verification and an output corrected or rejected, if one occurred. Explain the human engineering judgment involved. If no GenAI was used, state that explicitly and explain how the team produced and reviewed the work.*

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><p><em>Tools/models and tasks, or explicit non-use: [Answer]</em></p>
<p><em>Affected artifacts and extent of retained assistance: [Answer]</em></p>
<p><em>Output → verification → acceptance/correction/rejection → human judgment: [Repeat]</em></p>
<p><em>If no correction/rejection occurred: [State this and explain the checks performed]</em></p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 11. References

***Team work - complete within your team.***

***11.1 Sources and artifact references:*** *List the external sources cited in your report, such as provider documentation, regulations, standards, libraries, and course materials. Use a consistent citation style and enough information to locate each source. Include title, author/organization, version or date where available, and URL or publication details; include access dates for changing web documentation. Ensure in-text citations and artifact references resolve to the intended source/version. There is no required minimum source count.*

| *\[Reference ID\] Author/organization. Title. Version/date. URL or publication details. Access date where relevant.* |
|----|
