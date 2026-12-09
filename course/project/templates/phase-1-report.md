# Phase 1 Report Template

# 1. Regulatory Analysis

***1.1 Scope*** ***(2+ stakeholders, 2-3 sentences each):** Identify who must comply with the regulation, what activities or information are regulated, and which part(s) of the regulation your team is studying.*

| *Type your answers here…* |
|---------------------------|

***1.2 Key obligations:** Identify at least two software-relevant obligations. For each, provide:*

- *The source of the obligation*

- *Required action and applicable conditions*

- *Evidence that would demonstrate compliance*

- *The consequences of failing to meet the selected obligation*

| *Type your answers here…* |
|---------------------------|

***1.3 Ambiguity*** ***(3-4 sentences):** Identify one place where the regulation leaves room for interpretation or engineering judgment, and explain its effect on the project your team may decide to pursue.*

| *Type your answers here…* |
|---------------------------|

# 2. Modeling the Regulatory Challenge

*Develop models that make the important parts of the regulatory challenge explicit.*

***2.1 Workflow and boundary models*** ***\**
Create one or two diagrams showing the main participants, their responsibilities, and the major activities involved in addressing those obligations identified in Section 1.*

*Show decision points where a condition changes what happens next. State the condition as a question, label the possible outcomes, and show the action that follows each outcome. Include important exceptions—for example, missing information, a missed deadline, or a review finding that an obligation has not been met.*

*Show how the people, organizations, and external systems interact. Indicate which activities might benefit from software support and which responsibilities would remain outside that software’s scope. This boundary is preliminary and does not bind your team to a particular system design.*

*Simplify deliberately: include the activities, relationships, and decisions needed to understand the challenge. You do not need to represent every detail of the regulation or every possible exception.*

*Simple labeled boxes, stick figures, and arrows are acceptable. Formal UML notation is not required, though you may use it – specifically, consider models such as use case diagrams and activity diagrams. You may supply whiteboard drawing, (vetted) LLM drawing of your model, [<u>draw.io</u>](http://draw.io) or [<u>mermaid.js</u>](http://mermaid.js), etc.*

| *Upload diagram(s) here:* |
|---------------------------|

***2.2 Explanation (3–4 sentences)\**
Explain what the model helped you understand, and connect the model to an obligation or the regulatory challenge. State any important assumptions about how responsibilities are assigned or activities are performed.*

| *Type your answers here…* |
|---------------------------|

# 3. Existing-Solution Analysis

*Describe and compare two existing approaches that address (or could be used to address) aspects of this regulation. Look for existing:*

- *Commercial products*

- *Open-source systems*

- *Organizational processes*

- *Standards and technical guidance*

- *Research prototypes*

- *APIs, libraries, and platforms that could form part of a solution*

*For each of the two existing approaches, answer the following questions in 3-4 sentences.*

1.  ***Describe the solution:** Name the product, tool, or organizational process, briefly describe how it works, and cite your source.*

2.  ***What does it already address?** Explain which part of your identified problem it handles and what it does well.*

3.  ***How well does it fit your problem?** Describe a relevant limitation, an unmet need, or a question you would need to investigate before adopting it.*

4.  ***What does this mean for your project?** Explain whether you would reuse it, integrate with it, or develop your own approach, and justify that direction.*

*An existing solution may already address much of the problem. You do not need to demonstrate novelty; you need to explain what engineering work your team would undertake and why.*

***3.1 - Solution 1***

| *Type your answers here…* |
|---------------------------|

***3.2 - Solution 2***

| *Type your answers here…* |
|---------------------------|

# 4. Candidate Problem Statements

*Describe two candidate problems for which software could help satisfy, operationalize, or provide evidence about the regulatory obligations you studied. (3-4 sentences each)*

*Identify the stakeholder and what they need to accomplish. Explain the current approach, its limitations, and what software could improve. Reference the relevant obligation from Section 1 and describe an observable outcome that would indicate success.*

***4.1 - Candidate Problem 1***

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><strong>[Stakeholder]</strong> must <strong>[satisfy regulatory obligation / accomplish required outcome]</strong>, as required by <strong>[obligation from Section 1]</strong>.<br />
Today, they <strong>[describe the current workflow or approach]</strong>.<br />
However, <strong>[describe a specific limitation, difficulty, risk, or gap in that approach]</strong>.<br />
Software could <strong>[describe what software could improve]</strong>; success would be observable if <strong>[measurable or otherwise observable outcome]</strong>.</th>
</tr>
</thead>
<tbody>
</tbody>
</table>

***4.2 - Candidate Problem 2***

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr>
<th><strong>[Stakeholder]</strong> must <strong>[satisfy regulatory obligation / accomplish required outcome]</strong>, as required by <strong>[obligation from Section 1]</strong>.<br />
Today, they <strong>[describe the current workflow or approach]</strong>.<br />
However, <strong>[describe a specific limitation, difficulty, risk, or gap in that approach]</strong>.<br />
Software could <strong>[describe what software could improve]</strong>; success would be observable if <strong>[measurable or otherwise observable outcome]</strong>.</th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# 5. Concepts for candidate systems

***5.1 - Concept 1***

***Name and purpose (1–2 sentences):** Name the candidate system and identify its intended users. Reference the problem and key obligation (from section 1.2) it addresses.*

| *Type your answers here…* |
|---------------------------|

***Responsibilities and scope (2–3 sentences):** Explain the candidate system’s main responsibilities and the limits of its scope (Explain how it improves the current approach identified in Section 4).*

| *Type your answers here…* |
|---------------------------|

***Inputs and outputs (1–2 sentences):** Describe what information it receives and what result it produces, using domain language.*

| *Type your answers here…* |
|---------------------------|

***Evaluation (2 sentences):** Give one example use case and its expected observable result. Explain how another team could check that result (Refine/Reuse the observable outcome from section 4).*

| *Type your answers here…* |
|---------------------------|

***Engineering risk (2–3 sentences):** Identify the main technical uncertainty that could prevent the candidate system from working as intended. Explain its potential effect and one investigation or prototype that could reduce the uncertainty.*

| *Type your answers here…* |
|---------------------------|

***Potential reuse (1–2 sentences):** Identify an existing tool, component, or service that could provide part of the system’s functionality, and explain what you would reuse. If no suitable option has been identified, state that.*

| *Type your answers here…* |
|---------------------------|

***5.2 - Concept 2***

***Name and purpose (1–2 sentences):** Name the candidate system and identify its intended users. Reference the problem and key obligation (from section 1.2) it addresses.*

| *Type your answers here…* |
|---------------------------|

***Responsibilities and scope (2–3 sentences):** Explain the candidate system’s main responsibilities and the limits of its scope.*

| *Type your answers here…* |
|---------------------------|

***Inputs and outputs (1–2 sentences):** Describe what information it receives and what result it produces, using domain language.*

| *Type your answers here…* |
|---------------------------|

***Evaluation (2 sentences):** Give one example use case and its expected observable result. Explain how another team could check that result.*

| *Type your answers here…* |
|---------------------------|

***Engineering risk (2–3 sentences):** Identify the main technical uncertainty that could prevent the candidate system from working as intended. Explain its potential effect and one investigation or prototype that could reduce the uncertainty.*

| *Type your answers here…* |
|---------------------------|

***Potential reuse (1–2 sentences):** Identify an existing tool, component, or service that could provide part of the system’s functionality, and explain what you would reuse. If no suitable option has been identified, state that.*

| *Type your answers here…* |
|---------------------------|

# 6. Pod Findings

*After your team completes Sections 1–5, meet with the other teams in your pod. Record the meeting date and participating team and attendees, then write a 150–200-word summary in two paragraphs. Each pod-team should write its own independent summary.*

***Paragraph 1:** Summarize the most consequential finding from the pod discussion and explain how it changed or clarified your team’s analysis.*

***Paragraph 2:** Describe an important disagreement or unresolved question. Explain what further investigation is needed to help resolve this issue, and the alternatives worth considering in Phase 2. If there was no disagreement, that would be a miracle. However, in that case,identify a remaining uncertainty.*

| *Type your answers here…* |
|---------------------------|

# 7. References

*Include 5–8 distinct, relevant sources. Number sources in the order they first appear in your report, and reuse the same number whenever you cite that source again.*

*Place citations immediately after the supported claim. For a regulation, include the specific provision:*

- *General claim: “The tool supports component inventory analysis \[2\].”*

- *Regulatory claim: “The obligation includes documenting product components \[1, Annex I, Part II(1)\].”*

*Format each reference as follows:*

> ***\[Number\] Author or issuing organization. “Title.” Publication date or version, if available. URL. Accessed: YYYY-MM-DD.***

*Example:*

> *\[1\] European Parliament and Council of the European Union. “Regulation (EU) 2024/2847 (Cyber Resilience Act).” October 23, 2024.* *[<u>https://eur-lex.europa.eu/eli/reg/2024/2847/oj</u>](https://eur-lex.europa.eu/eli/reg/2024/2847/oj). Accessed: 2026-09-08.*

| *Type your answers here…* |
|---------------------------|
