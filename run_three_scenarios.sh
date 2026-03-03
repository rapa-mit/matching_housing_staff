#!/bin/bash
# Run three different weight scenarios and create Excel reports for each

echo "========================================================================"
echo "Running Three Matching Scenarios with Different Weight Parameters"
echo "========================================================================"
echo ""

# Scenario 1: weight = 0.001 (heavy preference for candidate choices)
echo "Scenario 1: weight = 0.001 (candidate-focused)"
echo "------------------------------------------------------------------------"
python3 model_pulp.py --weight 0.001
if [ $? -eq 0 ]; then
    mv result_pulp.csv result_pulp_0.001.csv
    python3 create_excel_report.py result_pulp_0.001.csv result_pulp_0.001.xlsx
fi
echo ""

# Scenario 2: weight = 1 (balanced)
echo "Scenario 2: weight = 1 (balanced)"
echo "------------------------------------------------------------------------"
python3 model_pulp.py --weight 1
if [ $? -eq 0 ]; then
    mv result_pulp.csv result_pulp_1.csv
    python3 create_excel_report.py result_pulp_1.csv result_pulp_1.xlsx
fi
echo ""

# Scenario 3: weight = 100 (heavy preference for house choices)
echo "Scenario 3: weight = 100 (house-focused)"
echo "------------------------------------------------------------------------"
python3 model_pulp.py --weight 100
if [ $? -eq 0 ]; then
    mv result_pulp.csv result_pulp_100.csv
    python3 create_excel_report.py result_pulp_100.csv result_pulp_100.xlsx
fi
echo ""

echo "========================================================================"
echo "All scenarios complete!"
echo "========================================================================"
echo "Output files:"
echo "  - result_pulp_0.001.csv / .xlsx"
echo "  - result_pulp_1.csv / .xlsx"
echo "  - result_pulp_100.csv / .xlsx"
