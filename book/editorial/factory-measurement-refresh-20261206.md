# Measurement audit, before manuscript changes

Primary window: March 12–December 6, 2026. Repository state is pinned to DocAble `84221cc017fed196d442ab6718301ecd0d899fe8`, committed December 6 at 22:21:18 EST (December 7 03:21:18 UTC). Calendar grouping uses America/Indiana/Indianapolis. There are 38 complete Thursday–Wednesday weeks through December 2, followed by partial week 39, December 3–6. Do not describe 39 complete weeks or extrapolate partial-week activity. Retained launch evidence was collected at 03:24:41 UTC; it is a retained-record census, not a complete launch log.

## Refreshed under existing definitions

* Landed work: **42,102** recovered nonempty, nonmerge work commits (41,514 through week 38 and 588 in partial week 39). Direct and expanded squash landings share a deduplicated identity set; integration bookkeeping is excluded. 85 source objects remain unavailable and one squash unresolved. Counts are retained activity records.
* Dispatches: **18,008** distinct explicit launch IDs, including one launch retained in the original study's preserved registration receipt but no longer recoverable from today's mutable registry. No inferred launches from terminal events. 17,565 through week 38; 443 in partial week 39.
* Final modeled inventory: **194** model modules; **71** consumers of at least two models; **287** static and **251** dynamic verifier files. These remain structural inventories; registered files do not establish execution. Week38 values:182/65/277/194.
* Requirements snapshot: **22 active requirements**, **6 stories**, **39 requirement–model links** (37 distinct model targets), **6 standards links**, **25 verifier references** (23 distinct), **7 enforcer references** (5 distinct). Zero active rows lack the required grounding or evidence-reference fields. These count references, not the execution or adequacy of the referenced evidence.
* LOC: the original cloc 2.02 instrument and category mapping are preserved. The final snapshot contains **684,920 production lines** and **2,671,517 apparatus lines**, a support ratio of **3.9**. New samples at weeks 35, 38, and 39 extend the original ten samples. The same 58 source lines remain outside the frozen partition at every new sample, matching the historical endpoint; they are not silently assigned to another category. See `book/data/docable-case-261206/code_size_manifest.json` and `size_ratios.csv`. No other census's narrower support scope is substituted.

## Historical-overlap reconciliation

A literal rerun initially produced 49,667 work commits. This was wrong. After repository history rewriting, the original capped-squash recovery (`preserved branch --not new main`) included thousands of old commits in two September squashes. The repaired miner uses the two original reviewed recovery receipts only when the complete ten-ID prefix and subject match. The recovered lengths remain13 and10, not6,820 and7,576. Other capped manifests cannot silently use that shortcut.

The repaired first31 weeks contain36,523 work commits compared with36,578 originally reported. All55 differences are identified:53 governance-catalog submodule-only commits became empty after history filtering; a squash containing two render-fidelity commits maps to the zero hash (pruned landing) in the repository's preserved filter-repo commit map. This is a history/census change, not a real decline in engineering activity. Counting definitions are unchanged; all weeks are recomputed on the current pinned history. Original and recomputed receipts are preserved.

Every model/module/consumer/static/dynamic count in the first31 weekly snapshots matches the original series exactly. First31 dispatch totals match after retaining the one original explicit registration event. First31 reviewed Epic totals remain428.

## Measurements not safely refreshed

* Epic completion claims require substantive review of explicit whole-Epic completion evidence. Directory placement is insufficient. The original reviewed448-event packet remains authoritative; it covers428 events throughOct14 and20 more throughOct19. There are149 newly closed roots outside that review packet. They are retained as **unreviewed**, never classified as zero completions or inferred successes. Public weekly data mark week32 partly reviewed and later weeks blank. Use a shaded unreviewed region in the chart. Do not call448 a complete end-of-window completion total.
* The six-month engineering-labor/cloud estimate, adoption narrative, and controlled document-evaluation cohorts have no newly supplied corresponding financial, labor, or outcome ledger. Keep their explicitly scoped original estimates/cohorts; changing the repository window does not change them.
* The prior reverse requirements coverage investigation (80 families,12linked,68unlinked including5out-of-scope) remains a separately scoped recorded investigation, not a current whole-registry metric. No new denominator is inferred from today's22requirements. The current requirements lint is registered blocking and not audit-only; its checks cover structural references, not all semantic or execution claims.

## New history

The requirements registry first appears at86fa03a1 (Dec5 19:28EST), its two orphan references are filled atb957d233 (Dec5 21:58EST), and the expanded operator corpus arrives at96647a25 (Dec6 14:34EST). Counts at these exact revisions are in requirements-history.csv. All fall within partial week39; there is no fabricated earlier requirements time series.

## Dependent manuscript and artifact sites

1. `book/latex/sources/part6/6.2-inside-docables-software-factory.tex`: opening measurement paragraph; factory-development introduction; activity caption; support-ratio paragraph and caption; inventory paragraph; December requirements paragraph.
2. `book/latex/sources/appendix-evidence-ledger/evidence-tables.tex`: G.9 observation window, missing-object count, activity table, inventory caption/table, LOC table; early sections' references to the current31-week reconstruction. Keep earlier receipts explicitly historical.
3. `book/data/metrics.json`: only engineering-window `seip_*` tokens and provenance; leave evaluation/UTA tokens unchanged. `seip_weeks` means38completeweeks, not39 bins. Add a distinct partial-week token or write partialweek39 explicitly.
4. `book/figures/docable-case-261109/generate.py`: currently hardcodes31weeks, xlim/ticks, label text and caption/description totals in both matplotlib and nativePGF paths. Read new261206 data, extend through39, markpartial39, and render missing Epic review as unavailable. Preserve evaluation plotting from its original cohort.
5. Generated `docable-seip-longitudinal-261109` and `docable-seip-capital-261028` SVG/PDF/TikZ; figure alt text/descriptions and corresponding projection metadata.
6. `book-models/refresh_book_metrics.py` currently labels the SEIP LOC tokens frozen atweek31; change their authority deliberately to the new frozen longitudinal receipt. Do not obtain them from its unrelated November6 narrow-support census.

Private source/evidence root: `book/data/local-evidence/factory-refresh-20261206/`. Public aggregate draft: `book/_design/drafts/measurement-refresh-20261206/data/docable-case-261206/`. No authored manuscript has been changed by this mining work.

## Integrated result

The authoring pass uses `book/data/docable-case-261206/` and the new `book/figures/docable-case-261206/generate.py`. The active charts retain their stable `docable-seip-longitudinal-261109` and `docable-seip-composition-261109` asset names so existing references remain intact. Older datasets and historical chart assets remain historical receipts.

The reviewed portable miner and regression tests are published at `tools/mine_factory_work.py` and `tests/test_mine_factory_work.py`. All five tests pass; a full extraction reproduces every one of the 42,102 work records. The private hash manifest covers 11,810 preserved files and remains ignored.
