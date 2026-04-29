# Round II — 2026 GRA Matching

This directory holds the **Round 2** data and tooling for the 26-27 GRA
placement cycle. Round 2 is run as a fully independent matching problem
(see `QUICK_REFERENCE.md` at the repo root for Round 1).

## Files in this directory

| File | Purpose |
|------|---------|
| `[Raul] Round II_*House Rankings*.csv`     | Raw export of the Round II house-ranking sheet (place here). |
| `[Raul] Round II_*Candidate Rankings*.csv` | Raw export of the Round II candidate-ranking sheet (place here). |
| `fix_house_names.py`     | Apply known house-name corrections to the raw CSVs. |
| `convert_round2_data.py` | Validate names + convert raw CSVs to algorithm format. |
| `a_house_pref.csv`       | (generated) algorithm input — house preferences. |
| `a_candidate_pref.csv`   | (generated) algorithm input — candidate preferences. |

## Workflow

From the repo root:

```bash
# 1. Drop the two Round II Google Sheets exports into this directory.
#    (Filenames must contain "Round II", "House Rankings" / "Candidate Rankings".)

# 2. Apply known name corrections (e.g. "Burton Connor" -> "Burton-Conner")
python3 data/2026/round2/fix_house_names.py

# 3. Validate + convert to algorithm format
python3 data/2026/round2/convert_round2_data.py

# 4a. Run all three weight scenarios + Excel reports
./run_round2_scenarios.sh

# 4b. Or run a single scenario manually
./model_pulp.py --weight 1 \
                --data-dir data/2026/round2 \
                --output   result_pulp_r2.csv
./create_excel_report.py result_pulp_r2.csv result_pulp_r2.xlsx \
                         --data-dir data/2026/round2
```

## Notes

- Round 2 is **independent** of Round 1: only candidates and positions that
  appear in the Round II sheets are considered. Round 1 winners must be
  excluded **upstream** (e.g. by removing them from the Round II sheets
  before export).
- The matcher (`model_pulp.py`) and report generator (`create_excel_report.py`)
  both accept `--data-dir`, so the same code path is used for Round 1 and 2.
- Outputs land in the repo root as `result_pulp_r2_*.csv` / `.xlsx` to keep
  them clearly distinguishable from Round 1 outputs (`result_pulp_*`).
