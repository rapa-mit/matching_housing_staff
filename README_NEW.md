# Assignment of Staff Candidates to Housing Positions

## 🆕 Recent Updates (March 2026)

**All bugs fixed!** The system now has:
- ✅ Consistent objective functions across all files
- ✅ Proper handling of infeasible cases
- ✅ Fixed weight parameters for balanced preferences
- ✅ Enhanced error checking and reporting
- ✅ **Two new open-source alternatives to Gurobi**

See [BUGFIXES.md](BUGFIXES.md) for complete details.

---

## Quick Start

### Option 1: OR-Tools (Recommended - Free)
```bash
# Install
pip install ortools pandas numpy

# Run
python3 model_ortools.py

# Run with custom weight
python3 model_ortools.py --weight 1.5
```

### Option 2: PuLP (Most Portable - Free)
```bash
# Install
pip install pulp pandas numpy

# Run
python3 model_pulp.py --weight 1.0
```

### Option 3: Gurobi (Commercial - Requires License)
```bash
# Requires Gurobi license
python3 model_gurobi.py
```

---

## Solver Comparison

| Feature | Gurobi | OR-Tools | PuLP/CBC |
|---------|--------|----------|----------|
| **Cost** | $1000s/year | FREE | FREE |
| **Speed** | Fastest | Very Fast | Fast |
| **Quality** | Optimal | Optimal | Optimal |
| **Installation** | Complex | Simple | Simplest |
| **License** | Required | None | None |
| **Recommendation** | If you have it | ⭐ Best choice | Most portable |

For this problem size (~20-50 positions), all solvers find optimal solutions in under 1 second.

---

## Problem Formulation

We solve an assignment problem matching graduate resident advisors to housing positions.

**Decision Variables:**
- Let `x[i,j] = 1` if candidate `i` is assigned to position `j` at house `k`, else `0`

**Objective:** Maximize weighted satisfaction
```
max Σ [(1/q[i,j])^w[j] + λ(1+1/p[i,j])^w[j]] × x[i,j]
```

**Where:**
- `q[i,j]` = candidate i's ranking of house j (1=best, 4=worst acceptable)
- `p[i,j]` = house j's ranking of candidate i (1=best, 5=worst acceptable)  
- `w[j]` = tier weight for position j (higher tier = higher priority)
- `λ` (lambda/weight) = parameter balancing candidate vs house preferences

**Constraints:**
1. At most one candidate per position: `Σ_i x[i,j] ≤ 1  ∀j`
2. At most one position per candidate: `Σ_j x[i,j] ≤ 1  ∀i`
3. Reject poor rankings: `x[i,j] = 0` if `q[i,j] ≥ 5` (candidates) or `p[i,j] ≥ 6` (houses)

**Weight Parameter (λ):**
- `λ > 1`: Favor house preferences
- `λ = 1`: Balanced (default)
- `λ < 1`: Favor candidate preferences

---

## Data Format

### House Preferences (`data/2024/a_house_pref.csv`)
```csv
idx,house_id,house,tier,r1,r2,r3,r4,r5
1,1,Xi Fellowship,3,24,21,30,,
2,2,MacGregor,2,20,37,,,
```
- `idx`: Position ID
- `house_id`: House identifier
- `house`: House name
- `tier`: Priority tier (higher = more important)
- `r1-r5`: Top 5 candidate IDs ranked by house

### Candidate Preferences (`data/2024/a_candidate_pref.csv`)
```csv
idx,Name,Baker,Burton Conner,Maseeh,McCormick,MacGregor,New Vassar,...
1,Anastasia Tsilia,4,4,4,4,4,1,4,4,...
2,Angelina Serafini,4,4,4,4,4,4,4,4,...
```
- `idx`: Candidate ID
- `Name`: Candidate name
- Columns 3+: Rankings for each house (1-4, where 1=top choice, 4=acceptable, 5+=reject)

---

## Installation

### Easy Installation (OR-Tools or PuLP)
```bash
./install_opensource.sh
```

### Manual Installation

#### For OR-Tools:
```bash
pip3 install ortools pandas numpy
```

#### For PuLP:
```bash
pip3 install pulp pandas numpy
```

#### For Gurobi (requires license):
```bash
pip3 install gurobipy pandas numpy
# Then configure Gurobi license
```

---

## Usage

### Command Line

Run with default weight (balanced preferences):
```bash
python3 model_ortools.py
```

Favor house preferences:
```bash
python3 model_ortools.py --weight 2.0
```

Favor candidate preferences:
```bash
python3 model_ortools.py --weight 0.5
```

### Compare Multiple Solvers
```bash
# Run all three
python3 model_gurobi.py    # If you have Gurobi
python3 model_ortools.py
python3 model_pulp.py

# Compare results
python3 compare_results.py
```

### Web Interface (Flask App)

```bash
# Build Docker image
docker build -t my-housing-app .

# Run with Gurobi
docker run -p 8080:8000 -t -i \
  --env=GRB_CLIENT_LOG=3 \
  --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro \
  my-housing-app

# Access at http://127.0.0.1:8080/
```

**Note:** Web interface uses Gurobi. To update to OR-Tools, modify `app/src/model_gurobi.py` 
or contact maintainer.

---

## Output

All solvers produce similar output:

```
======================================================================
ASSIGNMENT RESULTS
======================================================================
        House            Candidate  Tier  Rank House-Candidate  Rank Candidate-House
   Alpha Phi   Angelina Serafini     1                      2                     4
  New Vassar  Axel Vera Sanchez     1                      2                     4
    Chi Phi      Benjamin Lewis     1                      3                     1
...

Statistics:
  Total assignments: 19
  Candidates placed: 19 / 43 (44.2%)
  Positions filled: 19 / 19 (100.0%)

  Candidate satisfaction:
    Average rank: 2.89
    Got 1st choice: 7 (36.8%)
    Got top 2: 8 (42.1%)

  House satisfaction:
    Average rank: 1.95
    Got 1st choice: 12 (63.2%)
    Got top 2: 15 (78.9%)
```

Results saved to:
- `result.csv` (Gurobi)
- `result_ortools.csv` (OR-Tools)
- `result_pulp.csv` (PuLP)

---

## Files

### Core Implementation
- `model_gurobi.py` - Gurobi solver (fixed, requires license)
- `model_ortools.py` - **OR-Tools solver (recommended, FREE)** ⭐
- `model_pulp.py` - PuLP solver (most portable, FREE)

### Utilities
- `compare_results.py` - Compare outputs from different solvers
- `install_opensource.sh` - Easy installation script

### Web Application
- `app/app.py` - Flask web interface
- `app/src/model_gurobi.py` - Web app solver (fixed)

### Data
- `data/2024/` - Current year data
- `data/2023/` - Previous year data (for testing)

### Documentation
- `README_NEW.md` - This file (updated documentation)
- `README.md` - Original documentation
- `BUGFIXES.md` - Detailed list of bugs fixed and improvements

---

## Migration from Gurobi

### Step 1: Test (This Week)
```bash
# Install OR-Tools
pip install ortools

# Run parallel test
python3 model_gurobi.py      # Your current solution
python3 model_ortools.py     # New solution

# Compare
python3 compare_results.py
```

### Step 2: Validate (Next Week)
- Review comparison results
- Check that assignments are reasonable
- Verify satisfaction metrics

### Step 3: Deploy (When Ready)
- Replace `model_gurobi.py` calls with `model_ortools.py`
- Update documentation
- Remove Gurobi license dependency
- Save licensing costs! 💰

---

## Troubleshooting

### "Problem is infeasible"
- Check that houses ranked enough candidates
- Check that candidates ranked enough houses
- Verify data format is correct
- Try relaxing constraints (accept rank 5 for candidates)

### Different results from different solvers
- Small differences are normal (multiple optimal solutions may exist)
- Large differences indicate a bug - please report
- Use `compare_results.py` to quantify differences

### Slow performance
- For small problems (<100 positions), all solvers are fast (<1 second)
- For large problems (>1000 positions), Gurobi and OR-Tools are fastest
- PuLP/CBC is slower but still reasonable for <500 positions

---

## Contributing

Found a bug? Have suggestions? Please:
1. Check [BUGFIXES.md](BUGFIXES.md) for known issues
2. Create an issue with:
   - Your data format
   - Which solver you're using
   - Expected vs actual behavior
   - Error messages

---

## License

MIT License - See [LICENSE](LICENSE) file

---

## Acknowledgments

- Original implementation: MIT McCormick Housing
- Bug fixes and OR-Tools port: March 2026
- Optimization formulation based on stable matching literature

---

## References

- [Google OR-Tools Documentation](https://developers.google.com/optimization)
- [PuLP Documentation](https://coin-or.github.io/pulp/)
- [Gurobi Documentation](https://www.gurobi.com/documentation/)
- [Stable Matching Problem](https://en.wikipedia.org/wiki/Stable_marriage_problem)
