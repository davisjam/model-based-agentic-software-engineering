<!-- GENERATED from book/latex/sources/appendix-teaching-mage/assessing-competence.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

When students can delegate implementation, a working product supplies only part of the evidence needed for assessment. We also need to know whether the students understand the engineering decisions, can evaluate the resulting work, and can respond when conditions change. Project artifacts and demonstrations make their claims available for examination. Requirements, models, design records, tests, and operational evidence allow an assessor to follow a consequential decision through the project. The amount of material submitted matters less than whether it supports that examination.

The course combines this project evidence with individual oral examinations. An early examination concerns the regulation, specification, and design; a later one concerns the realized system and its validation. This separates a team’s accomplishment from an individual’s understanding without requiring students to perform every implementation task unaided. The examiner can begin with a claim in the student’s own project, ask why it matters, and follow the answer into a model, a design choice, a test, or the relevant code. An unexpected case then tests whether the student can reason beyond the prepared account.

For example, questions of the following kind can expose the reasoning behind an engineering artifact:

- Which requirement justifies this obligation, and what would change if that requirement changed?
- Why did you choose this model or design over the alternatives you considered?
- What does this passing test establish, and which important behavior has it not examined?
- If an agent proposes changing this component, what would you investigate before accepting the change?

These are illustrative questions, not a fixed examination script. Their answers depend on the student’s project and should invite further investigation of its particulars.

Assessment should also distinguish an imperfect decision from an inability to reason about it. A student who can identify a failed assumption, explain its consequences, and propose an appropriate repair demonstrates a different competence from one who can only reproduce an agent’s explanation. Conversely, a polished model is weak evidence of learning if the student cannot explain its relationships or interpret its analysis. Students should be able to use agents openly while remaining responsible for the engineering claims they defend. Where understanding a defect requires inspecting code, they must be able to do that too. The objective is informed direction and evaluation of engineering work, including the ability to intervene when the available machinery is inadequate.
