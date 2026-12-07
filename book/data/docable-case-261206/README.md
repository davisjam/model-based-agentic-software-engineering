# DocAble factory measurements through December 6, 2026

These aggregate files extend the original longitudinal reconstruction. The pinned source is `84221cc017fed196d442ab6718301ecd0d899fe8`, committed December 6 at 22:21:18 EST. Project weeks begin Thursday, March 12, in America/Indiana/Indianapolis. Weeks 1–38 are complete; week 39 ends at the pinned cutoff. No partial-week extrapolation is used.

`weekly.csv` reports 42,102 recovered landed work commits and 18,008 retained explicit launch IDs. Registered model, consumer, and verifier counts describe structural inventories. Launch retention is incomplete. Missing source objects and unresolved squashes are separately counted. The Epic column retains its historical name `epics_first_closed`, but contains the original reviewed completion-claim classification, not an automatic count of closed directories. Week 32 has only partial review coverage; later values are blank. A blank is unavailable evidence, not zero activity. The chart omits Epic bars from week 32 onward.

The first 31 weeks are recomputed against the pinned rewritten history. Their work count changes from 36,578 to 36,523: 53 submodule-only commits become empty, and a pruned squash removes two source commits. All earlier model/consumer/verifier inventories match exactly. Original capped-squash receipts prevent old branches from being mistaken for additional work after rewriting. The private receipts enumerate each difference.

`code_size_mapped.csv` and `size_ratios.csv` preserve the original ten samples and add weeks 35, 38, and 39. The original cloc 2.02 instrument and group definitions remain fixed at `9fb6b111497cc14ef27931936f7e8aeff645bfec`. Apparatus excludes historical/snapshot documentation. The original 58 unclassified source lines remain unclassified in each new sample. The endpoint has 684,920 production lines and 2,671,517 apparatus lines (ratio 3.9). The manifest records source and instrument hashes.

`requirements-snapshot.json` and `requirements-history.csv` count declarations and references at exact pinned revisions. References do not demonstrate execution or adequacy of the referenced evidence. `effectiveness.json` is unchanged from the independent original document-evaluation cohort; this refresh supplies no new outcome or financial ledger.

The portable work miner can be run with the private receipt package and retained DocAble objects:

```sh
python3 tools/mine_factory_work.py --repo /path/to/docable --ref 84221cc017fed196d442ab6718301ecd0d899fe8 --capped-receipts /path/to/capped-squash-receipts.json --out /path/to/output
python3 tests/test_mine_factory_work.py
```

The full private reproduction scripts, verbatim evidence, and hash manifest are retained in the book repository's ignored `book/data/local-evidence/factory-refresh-20261206/` directory. Public aggregates do not expose the underlying private source inventory.

Publication CSVs use LF line endings; the private evidence retains the original extraction bytes. Normalization changes no field values.

## Later requirements spot-check

`requirements-spotcheck-261207.json` records a requirements-only check at DocAble revision `25d950e607327d3bf78597b90df6a0f3ac3271d0` (December 7, 2026, 09:53:17 -05:00). The registry and requirements-specific checks are unchanged. Twenty of the 22 active requirements declare verifier references and six declare enforcer references; these populations overlap. The counts describe declarations, not execution, enforcement effectiveness, or semantic adequacy. A new source report is preserved privately with the pinned registry and checks under evidence record FS-01.

The common longitudinal and source-size census remains pinned to December 6. This spot-check does not extend those series or replace their denominators.
