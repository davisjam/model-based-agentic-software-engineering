<!-- GENERATED from book/latex/sources/appendix-operators-reference/governance-conversion.tex; edit the LaTeX source, then run tools/mage_latex.py sync. -->

*What should the environment learn from this recurrence?*

When the same kind of failure recurs, ask whether the environment should change. First classify what keeps going wrong: missing knowledge, a weak representation, an implicit requirement, late evidence, misplaced enforcement, a failed mechanism, an architectural weakness, or an obsolete control. Then decide whether the lesson is worth making durable.

Engineering Capital asks whether existing structure still earns its keep; Governance Conversion asks whether a recurring lesson should change that structure.

The conversion decision has three stages:

- **Classify the gap.** Identify the recurring problem rather than its latest symptom: missing knowledge, representation, requirement, evidence, enforcement, mechanism, architecture, or an obsolete control.
- **Choose the durable response.** Possible responses include a representation, constraint, sensor, gate, procedure, architectural change, retirement of stale machinery, or deliberate retention of human judgment. Improving the checks may support an advisory check or a gate.
- **Price the investment.** Build the response only when expected recurrence cost and consequence justify both construction and carrying cost.

``` text
GOVERNANCE CONVERSION
"What should the environment learn?"
Recurring event
      ↓
CLASSIFY THE GAP
knowledge · representation · requirement · evidence
enforcement · mechanism · architecture · obsolete control
      ↓
CHOOSE THE RESPONSE
model · constraint · sensor · gate
checking · procedure · redesign · retire · keep human
      ↓
PRICE THE INVESTMENT
future value > construction + carrying cost ?
```

The goal is fewer costly recurrences and durable responses that repay their carrying cost. Cheap, rare failures may remain unconverted.

See [{{sec:governance-conversion}}](4.4-governance-conversion.html) for the full treatment.
