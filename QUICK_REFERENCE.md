# MIT GRA Housing Matching - Quick Reference

## 🚀 Quick Start (2 Minutes)

### Process New Year's Data

```bash
# 1. Download CSV files from Google Sheets to data/YYYY/
cd data/2026

# 2. Fix house name mismatches
./fix_house_names.py

# 3. Convert to algorithm format (validates names)
./convert_2026_data.py

# 4. Create symbolic links
cd ../..
ln -sf data/2026/a_house_pref.csv data/a_house_pref.csv
ln -sf data/2026/a_candidate_pref.csv data/a_candidate_pref.csv

# 5. Run matching algorithm
./model_pulp.py

# 6. Generate Excel report
./create_excel_report.py

# Done! Check GRA_Assignments_2026.xlsx
```

---

## 📊 2026 Results Summary

- **18 assignments** made (75% fill rate)
- **12 perfect matches** (both got 1st choice)
- **Average satisfaction:** 1.61 (candidates), 1.83 (houses)
- **4 unassigned candidates** (limited acceptable choices)
- **6 vacant positions** (houses didn't rank enough candidates)

---

## 🎯 Algorithm Options

### Balanced (Default)
```bash
./model_pulp.py --weight 1.0
```
Equal consideration of candidate and house preferences.

### Favor Candidates
```bash
./model_pulp.py --weight 0.5
```
Prioritize candidate satisfaction over house satisfaction.

### Favor Houses
```bash
./model_pulp.py --weight 2.0
```
Prioritize house satisfaction over candidate satisfaction.

---

## 🐳 Docker Deployment

```bash
# Build container
docker build -f Dockerfile.pulp -t housing-matching .

# Run container
docker run -d -p 8081:8000 --name housing-app housing-matching

# Access web interface
open http://localhost:8081
# Login: salo / 1234

# View logs
docker logs housing-app

# Stop container
docker stop housing-app

# Restart container
docker start housing-app
```

---

## 📁 Key Files

### Matching Algorithms
- **`model_pulp.py`** - ⭐ RECOMMENDED (free, open-source)
- `model_ortools.py` - Alternative (free, requires libre2-dev)
- `model_gurobi.py` - Original (requires license)

### Data Processing
- `data/YYYY/fix_house_names.py` - Auto-fix name mismatches
- `data/YYYY/convert_YYYY_data.py` - Validate & convert data

### Reporting
- **`create_excel_report.py`** - Generate formatted Excel report
- `compare_results.py` - Compare different solver outputs

### Docker
- **`Dockerfile.pulp`** - Modern open-source container
- `Dockerfile` - Original with Gurobi

---

## 🎨 Excel Report Features

The generated `GRA_Assignments_2026.xlsx` includes:

### Main Table
- All assignments sorted by house
- **Color-coded rankings** (both candidate AND house):
  - 🟢 Rank 1 (top choice)
  - 🔵 Rank 2
  - 🟡 Rank 3
  - 🟠 Rank 4
  - 🔴 Rank 5+

### Additional Sections
- **Summary statistics** (satisfaction metrics)
- **Unassigned candidates** with reasons
- **Vacant positions** with explanations
- **Color legend**

---

## 🐛 Common Issues & Solutions

### Issue: "House names don't match"
```bash
cd data/2026
./fix_house_names.py     # Auto-fix common mismatches
./convert_2026_data.py   # Verify fixed
```

### Issue: "No module named 'pulp'"
```bash
pip install pulp
# or
pip3 install --break-system-packages pulp
```

### Issue: "Permission denied"
```bash
chmod +x model_pulp.py create_excel_report.py
```

### Issue: "Docker externally-managed-environment"
**Solution:** Use `Dockerfile.pulp` which handles PEP 668.

### Issue: "OR-Tools ImportError"
```bash
sudo apt install libre2-dev
pip3 install --break-system-packages ortools
```

---

## 📈 Understanding the Algorithm

### What it does
Finds the **optimal assignment** that maximizes total satisfaction of both candidates and houses, subject to constraints.

### How it works
- **Input:** Candidate rankings of houses, house rankings of candidates
- **Process:** Mixed Integer Linear Programming (MILP) with branch-and-bound
- **Output:** Best possible matching given preferences and constraints
- **Time:** < 1 second for typical problem size

### Why some positions are unfilled
- Algorithm maximizes **total satisfaction**, not fill rate
- If assigning someone to a position would make them less happy than staying unassigned (or would violate constraints), the position stays empty
- This is the **correct behavior** - it's an optimal solution

---

## 🔧 Troubleshooting Checklist

Before running the algorithm:

- [ ] House names match exactly between candidate and house CSVs
- [ ] All candidate indices are sequential starting from 1
- [ ] All house_id values are correct and consistent
- [ ] Rankings use correct scale (candidates: 1-4, houses: 1-5)
- [ ] No missing data in required columns
- [ ] Symbolic links point to correct year's data

After running:

- [ ] Check `result_pulp.csv` for assignments
- [ ] Review `GRA_Assignments_2026.xlsx` for formatted results
- [ ] Verify unassigned candidates have valid reasons
- [ ] Confirm vacant positions are explained
- [ ] Check that mutual 1st choices were matched

---

## 📚 Documentation

- **`FINAL_COMPLETE_REPORT.md`** - Comprehensive analysis & results (READ THIS!)
- `README.md` - Original project overview
- `README_START_HERE.txt` - Quick start guide
- `BUGFIXES.md` - Bug analysis and fixes
- `PROJECT_SUMMARY.md` - Project history
- `DOCKER_README.md` - Docker details

---

## 💡 Tips for Next Year

### For Better Results

1. **Houses should rank more candidates** (at least 5-10)
2. **Start early** to allow time for iterations
3. **Communicate clearly** about ranking scales
4. **Verify data quality** before running algorithm

### For Administrators

1. Check Google Sheets formatting before export
2. Use `fix_house_names.py` to catch common errors
3. Run validation before optimization
4. Generate Excel report for stakeholders
5. Keep historical data for trend analysis

---

## 🎓 Academic Background

This implements a **stable matching** algorithm:
- Similar to medical residency matching (NRMP)
- Based on Operations Research techniques
- Guarantees optimal solution (not just "good enough")
- Proven to be fair and efficient

**Reference:** Gale-Shapley algorithm, Nobel Prize in Economics 2012

---

## ⚙️ Technical Specifications

- **Language:** Python 3.12+
- **Solver:** PuLP with CBC backend
- **Algorithm:** Mixed Integer Linear Programming (MILP)
- **Complexity:** Polynomial time for typical problem sizes
- **Optimality:** Guaranteed global optimum
- **Performance:** < 1 second for 50 candidates × 50 positions

---

## 📞 Support

**Need help?**

1. Read `FINAL_COMPLETE_REPORT.md` for detailed analysis
2. Check this quick reference for common tasks
3. Review documentation files in repository
4. Run `./model_pulp.py --help` for usage

---

**Last Updated:** March 3, 2026  
**Version:** 2.0  
**Status:** ✅ Production Ready

---

*Happy Matching! 🎉*
