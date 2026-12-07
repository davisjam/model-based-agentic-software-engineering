<!-- GENERATED from book/latex/sources/appendix-teaching-mage/assessing-competence.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

When students can delegate implementation, a working product supplies only part of the evidence needed for assessment. We also need to know whether the students understand the engineering decisions, can evaluate the resulting work, and can respond when conditions change. Project artifacts and demonstrations make their claims available for examination. Requirements, models, design records, tests, and operational evidence allow an assessor to follow a consequential decision through the project. The amount of material submitted matters less than whether it supports that examination.

In the tradition of problem-based and project-based learning [cite: barrows1986taxonomy;thomas2000projectlearning;hmelosilver2004problem], I have deliberately left some technical material untaught in my software engineering course, expecting students to acquire the necessary knowledge through investigation, experimentation, and failure. During the 2026 offering, I observed that students could complete project activities with the assistance of coding agents without necessarily acquiring the knowledge those activities were intended to teach.

Instructors employing these pedagogical approaches should therefore incorporate incremental assessments of individual competence throughout the project. These assessments should distinguish what students have learned from what they have accomplished with assistance, allowing instructors to identify gaps in understanding while there is still time to address them [cite: black1998assessment].

The course combines this project evidence with individual oral examinations. An early examination concerns the regulation, specification, and design; a later one concerns the realized system and its validation. These examinations help assess individual understanding separately from team accomplishments without requiring students to perform every implementation task unaided [cite: davis2026delegationeducation]. The examiner can begin with a claim in the student’s own project, ask why it matters, and follow the answer into a model, a design choice, a test, or the relevant code. An unexpected case then tests whether the student can reason beyond the prepared account.

For example, I ask students questions such as these:

- Does your system work? How do you know? What aspects of its behavior remain unverified?
- Why did you choose this architecture? What alternatives did you consider?
- Is your system secure? What evidence supports that judgment?
- How does your system perform under load? What are its bottlenecks?
- Which engineering decisions did you delegate, and how did you establish that the results were acceptable?
- Did you engineer this software? Justify your answer.

The examiner can pursue each answer through the particulars of the student’s project, asking the student to explain relevant models, implementation decisions, and evidence.

Assessment should also distinguish an imperfect decision from an inability to reason about it. A student who can identify a failed assumption, explain its consequences, and propose an appropriate repair demonstrates a different competence from one who can only reproduce an agent’s explanation. Conversely, a polished model is weak evidence of learning if the student cannot explain its relationships or interpret its analysis. Students should be able to use agents openly while remaining responsible for the engineering claims they defend. Where understanding a defect requires inspecting code, they must be able to do that too. Students must learn to direct and evaluate engineering work, and to intervene when necessary.
