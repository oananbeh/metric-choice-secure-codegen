# Replication package

**Does the best secure code generation method depend on the metric and the model? A reanalysis of published results**

This package holds the extracted table values, the evidence map and the analysis code for the paper. One command regenerates every calculated table and checks 183 numbers printed in the paper.

The study reanalyzes published numbers. It runs no language model and needs no GPU, API key or network access.

## Reproduce

Requirements: a POSIX shell, Python 3.10 or later, and matplotlib.

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
sh reproduce.sh
```

The run takes well under a minute. It works in a temporary copy, starts from empty output folders and ends with `All saved tables reproduced.` Any difference stops it with a nonzero exit code. Your saved files stay unchanged. The two figures are redrawn but not compared byte by byte, because PDF files store their creation time.

## Where each result comes from

| Paper | Script | Output |
|---|---|---|
| RQ1, losses by selection rule | `decision.py`, `measurement.py` | `records/comparison.csv`, `records/choices.csv` |
| RQ1, reconstruction and ordering | `measurement.py` | `records/compatibility.csv`, `records/pair_checks.csv`, `records/by_table.csv`, `records/margin.csv` |
| RQ1, three-setting subsets | `decision.py` | `records/triples.csv` |
| RQ1, Mistral-7B discrepancy | `substitution.py` | `records/mistral_substitution.csv` |
| RQ2, held-out families and two-option menus | `transfer.py` | `results/transfer.csv`, `results/transfer_summary.csv` |
| RQ2, random choice and winner of each model | `reference_points.py` | `results/transfer_reference.csv`, `results/model_winners.csv` |
| RQ2, held-out models | `model_holdout.py` | `results/model_holdout.csv` |
| RQ2, source weights (figure) and interval stress test | `sensitivity.py` | `results/weights.csv`, `results/family_scores.csv`, `results/interval_stress.csv`, `figures/weight.pdf` |
| RQ2, CWEval and BaxBench | `transfer.py` | `results/external.csv` |
| RQ3, bounds (figure) and minimax regret | `measurement.py`, `bounds.py` | `records/duo_rows.csv`, `records/duo_bounds.csv`, `records/sensitivity_duo.csv`, `records/regret.csv`, `figures/bounds.pdf` |
| RQ3, validation tuning. Discussion, diagnosis | `other.py` | `records/heldout.csv`, `records/diagnosis.csv`, `records/length_control.csv`, `records/parameter_choices.csv` |
| Appendix, scope sensitivity | `evidence_map.py` | `records/sensitivity.csv` |
| Appendix, search and screening counts | `screening.py` | checks `map/` |
| Numbers printed in the paper | `paper_values.py` | `results/paper_values.csv` |

`check.py` rebuilds all 605 transfer selections with separate code and verifies the hash of the analysis plan.

## Contents

| Path | Content |
|---|---|
| `data/`, `inputs/` | Values copied from the published tables. `source_tables.csv` is in both folders and the check requires identical copies. |
| `scripts/` | Analysis code. |
| `records/`, `results/`, `figures/` | Generated outputs, plus four files coded or transcribed by hand: `records/extraction.csv` (the 30-report evidence map), `records/classification_check.csv`, `records/sweep.csv` and `results/references.csv`. |
| `map/` | Search log, retrieval metadata, duplicates, screening decisions, exclusions, second screen and the late arXiv check. |
| `design.md`, `plan.sha256` | Transfer plan written after the source scores were seen and before the transfer losses were computed. It is not a preregistration. |
| `methods.md` | Source of each table, definitions, and one correction. |

### Column codes

| Code | Meaning |
|---|---|
| F, C, J, R | Functional rate, security conditional on passing, joint rate, and the security ratio of each study, in percent |
| M | Product F × C / 100. Older record files call it `P` or `proxy`. |
| X, IV, V | SCS-Code Tables 10, 4 and 5 |
| SE8 | SafeEdit Table 8 |
| DG1, DG2 | DeepGuard Tables 1 and 2 |
| Task G, D, I, R | Generation, diagnosis, integrity, repair (evidence map only) |
| Outcome J, S, P, B | Joint, separate, structural proxy, ambiguous composite (evidence map only) |

Rows reuse models, benchmarks and methods. Do not treat the number of rows as a sample size.

## What cannot be rerun

- **Searches.** Indexes and rankings change. The package stores the queries, dates, limits and results instead.
- **Screening and evidence coding.** These steps relied on an AI-assisted workflow. The decisions are recorded, but a rerun would not repeat them exactly. No human performed a second screen.
- **The second retrieval filter.** `scripts/rescue_filter.py` needs the abstracts of 1,257 excluded records. The package omits third-party abstracts. OpenAlex identifiers are in `map/retrieved_records.csv`. With the archived abstracts, the script returns the 290 saved candidates.

## Notes on the map files

- `map/retrieved_records.csv` lists the 1,603 retrieved records. It gives abstract lengths, not abstracts, because the deduplication rule uses the length.
- The original deduplication script was not preserved. `scripts/screening.py` holds a version rewritten in December 2026, after the screening, from the documented rule. It reproduces all 211 saved removals, with the same kept record and match reason for each. The rule for near-empty titles (fewer than four Latin letters or digits) was inferred from the saved list.
- `scripts/rescue_filter.py` keeps the original search patterns. Only the code around them was rewritten.
- Two blank screening forms, `second_screen.csv` (97 records) and `extension_screen.csv` (6 records), were left out. Their decision columns were never filled in. The second-screen decisions are in `map/screen97.csv`, and the six extension reports are in `records/extraction.csv`.
- Two records marked `empty_or_invalid_title` have Chinese and Greek titles. Title normalization keeps only Latin letters and digits.
- `map/search.ndjson` omits 17 queries about journal scope and rankings. They were not part of the evidence search.
- In `map/E3_crosswalk.csv` and `map/screen97.csv`, paths such as `archive/included_studies.csv` and `blind.csv` name working files that contain abstracts and are not distributed.

## License and citation

Code is under the [MIT License](LICENSE). The authors' annotations, codings and derived tables are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retrieval metadata come from OpenAlex, which releases them under CC0. Numbers copied from published tables belong to the cited studies. Please cite those studies when you use them.

Citation details are in `CITATION.cff`.
