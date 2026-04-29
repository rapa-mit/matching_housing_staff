#!/bin/bash
# Run three Round 2 (2026) matching scenarios with different weight parameters
# and create Excel reports for each.
#
# Prerequisite: data/2026/round2/a_house_pref.csv and a_candidate_pref.csv
# already exist (run data/2026/round2/convert_round2_data.py first).

set -e

DATA_DIR="data/2026/round2"

if [ ! -f "$DATA_DIR/a_house_pref.csv" ] || [ ! -f "$DATA_DIR/a_candidate_pref.csv" ]; then
    echo "ERROR: Round 2 data not found in $DATA_DIR"
    echo "Run the converter first:"
    echo "  python3 $DATA_DIR/fix_house_names.py     # optional"
    echo "  python3 $DATA_DIR/convert_round2_data.py"
    exit 1
fi

echo "========================================================================"
echo "Running Three Round 2 Matching Scenarios"
echo "Data dir: $DATA_DIR"
echo "========================================================================"
echo ""

run_scenario () {
    local weight=$1
    local label=$2
    local out_csv="${DATA_DIR}/result_pulp_r2_${weight}.csv"
    local out_xlsx="${DATA_DIR}/result_pulp_r2_${weight}.xlsx"

    echo "Scenario: weight = $weight ($label)"
    echo "------------------------------------------------------------------------"
    python3 model_pulp.py --weight "$weight" \
                          --data-dir "$DATA_DIR" \
                          --output "$out_csv"
    python3 create_excel_report.py "$out_csv" "$out_xlsx" \
                                   --data-dir "$DATA_DIR"
    echo ""
}

run_scenario 0.001 "candidate-focused"
run_scenario 1     "balanced"
run_scenario 100   "house-focused"

echo "========================================================================"
echo "All Round 2 scenarios complete!"
echo "========================================================================"
echo "Output files (in $DATA_DIR/):"
echo "  - result_pulp_r2_0.001.csv / .xlsx"
echo "  - result_pulp_r2_1.csv / .xlsx"
echo "  - result_pulp_r2_100.csv / .xlsx"
