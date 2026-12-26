# Quantitative data and provenance

The numerical analysis uses published table values only. The transfer plan was recorded before computing transfer losses and after the published scores had been inspected. It is not a preregistration. File design.md records its scope. Read the paper for definitions and source-specific limitations.

| File | Source | Content |
|---|---|---|
| source_tables.csv | [SCS-Code v1](https://arxiv.org/html/2603.11212v1) X, IV, V, [SafeEdit](https://doi.org/10.1145/3832254) 8, [DeepGuard](https://aclanthology.org/2026.acl-long.907.pdf) 1–2 | F functional, C conditional, J joint, R study security rate. All percentages. |
| recheck.csv | IV, 8 and 1 above | Second text parse for 77 rows ordered as in each input panel. Line numbers refer to retrieved text, not printed lines. h fields give Table IV marginal half-widths. |
| duo.csv, duo_sensitivity.csv, selection.csv | [DuoSteer](https://aclanthology.org/2026.emnlp-main.923.pdf) 3–4 and 9–12 | F denotes correctness, V detected vulnerability. Blank Table 11 V fields are filled from the main table in sensitivity analysis. |
| parameters.csv | DeepGuard 9–10 | Overlapping layer and temperature sensitivity analyses |
| alignment.csv, line.csv | [Pintore](https://arxiv.org/pdf/2510.11202) 4, [Yamasaki](https://arxiv.org/pdf/2612.19705) 9 | Alignment and average precision on 0–1 scale, top-k percentages. Missing LineVul result omitted. |
| cweval.csv | [CWEval](https://arxiv.org/pdf/2501.08200) I and II | 19 row appearances. A–D are family groups and E–I are pairs. Column digits denote the attempt budget. J denotes func-sec. |
| bax.csv | [BaxBench](https://arxiv.org/pdf/2502.11844) 2 | Six cells on 351 compatible tasks, absolute pass and secure-pass percentages. |

The 605 recorded rule applications consist of 12 family folds, 19 model folds and 90 family-by-pair cases, each with five rules. The 90 cases count 4×3, 5×3 and 3×21. These are interdependent recombinations, not an effective sample size. Column versus_J gives proxy loss minus J loss. The target oracle picks a common option within each held-out group. IV, SE8 and DG1 identify source tables. Pair-only comparisons are exhaustive sensitivity checks and exclude no candidate pair. The variable P in the older choices file means M in the article. Code P in the evidence map means structural proxy. A zero indicates an observed numerical tie or agreement, never proof of equivalence.

The robustness output interval_stress.csv treats each reported marginal endpoint as feasible independently. The worst-case loss compares distinct alternatives only. weights.csv uses an exact rational crossover plus a one-percentage-point grid. At equality the two options tie. The lead is negative when CodeGuard+ wins. Each other candidate trails the upper envelope at both endpoints and the crossover, so linearity excludes an intervening win.

## Correction, December 23, 2026

The first extraction and the second parse shared one error. SafeEdit Table 8 gives 57.60 for the conditional security of CoSec on Qwen2.5-Coder-3B. Both files held 56.70. A comparison of all 112 rows with the arXiv versions found the error, and both files now hold 57.60. Rounding-compatible rows change from 45 to 46 of 112. Strict pair reversals for C in SafeEdit Table 8 change from two to three. No selected option, loss or transfer result changes.

`scripts/substitution.py` tests the discrepancy between the Mistral-7B rows of SCS-Code Tables 4 and 5. Its output is `records/mistral_substitution.csv`.

`scripts/reference_points.py` lists the joint winner of each model and the expected loss of a uniform random choice for each withheld family. Outputs are `results/model_winners.csv` and `results/transfer_reference.csv`.

model_holdout.csv repeats the leave-one-model-out check with equal weights for the remaining models and with equal weights for the remaining families. transfer_summary.csv (design block) uses equal model weights. The main family holdout always weights families equally.

## Checks added for the public package

`scripts/evidence_map.py` computes the scope counts in `records/sensitivity.csv` from `records/extraction.csv`. An earlier copy of that file predated the full-text check of VulProbe and gave 28 text-checked entries. The paper and the current file give 29.

`scripts/screening.py` rebuilds all 211 removals from the retrieval metadata and checks the counts in the search appendix. `scripts/paper_values.py` compares 183 printed values with the outputs.
