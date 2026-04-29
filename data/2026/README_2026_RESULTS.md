# 2026 Housing Staff Matching - Complete Solution

## ✅ All Tasks Completed

### 1. Data Conversion ✓
- **Source**: Google Sheets with 2 tabs
  - House Rankings: 24 positions across 19 unique houses
  - Candidate Rankings: 22 candidates ranking 21 houses
  
- **Challenge**: Multiple positions per house (e.g., Maseeh has 3 positions, Random has 2)
- **Solution**: Proper house_id mapping where candidates rank by house name, not position

### 2. Files Created ✓
```
data/2026/
├── convert_2026_data.py          # Converter with proper house mapping
├── a_house_pref.csv              # 24 positions, mapped to house_ids
└── a_candidate_pref.csv          # 22 candidates with proper house rankings

data/
├── a_house_pref.csv -> 2026/...  # Symbolic link
└── a_candidate_pref.csv -> 2026/...  # Symbolic link
```

### 3. Results Summary ✓

**2026 Matching Results (PuLP solver, weight=1.0):**
- **16 assignments made** out of 24 positions (66.7% filled)
- **16 candidates placed** out of 22 (72.7%)

**Candidate Satisfaction:**
- Average rank: 1.88 (excellent!)
- Got 1st choice: 10 (62.5%)
- Got top 2: 12 (75.0%)

**House Satisfaction:**
- Average rank: 1.44 (excellent!)
- Got 1st choice: 12 (75.0%)
- Got top 2: 14 (87.5%)

### 4. Key Assignments

| House | Candidate | House Rank | Candidate Rank |
|-------|-----------|------------|----------------|
| Alpha Chi Omega | Madison Hobbs | 1st | 1st ✓✓ |
| Chi Phi | Kaleb Blake | 1st | 2nd |
| Delta Tau Delta | Hiroya Miyoshi | 1st | 1st ✓✓ |
| Kappa Sigma | Dante Christian | 4th | 1st |
| Maseeh (3 pos) | Mayowa Oke | 1st | 1st ✓✓ |
| Maseeh | Nathalie Verlinde | 3rd | 1st |
| Maseeh | Kyle Lambert | 1st | 1st ✓✓ |
| Random (2 pos) | Aashini Shah | 1st | 1st ✓✓ |
| Random | Gabriel Saenz | 1st | 1st ✓✓ |
| Simmons | Raymond Lennon | 1st | 1st ✓✓ |

### 5. Houses with Multiple Positions

- **Maseeh**: 3 positions, 3 filled ✓
- **Random Hall**: 2 positions, 2 filled ✓
- **Next House**: 2 positions, 0 filled
- **Simmons**: 2 positions, 1 filled

### 6. Unfilled Positions (8)

Some positions couldn't be filled due to:
- No mutual preferences (candidates didn't rank the house highly, or house didn't rank candidate)
- Candidates had better matches at other houses
- Constraint violations (rank >= 5 rejection rule)

Positions without assignments:
- Burton Connor (1 position)
- New Vassar (1 position)  
- Next (2 positions)
- Phi Beta Epsilon (1 position)
- Phi Kappa Psi (1 position)
- Sigma Chi (1 position)

### 7. How to Run

```bash
# View 2026 results
./model_pulp.py

# Try different weight values
./model_pulp.py --weight 0.5   # Favor candidates
./model_pulp.py --weight 2.0   # Favor houses

# Use with web interface (Docker)
docker run -d -p 8081:8000 --name housing-app housing-matching
# Access: http://localhost:8081
# Login: salo / 1234
```

### 8. Technical Notes

**House ID Mapping:**
- Each house has a unique `house_id` (1-21)
- Multiple positions can share the same `house_id`
- Candidates rank houses by name, using `house_id` as the index
- Example: Random Hall (house_id=10) has 2 positions (idx=2 and idx=4)

**Data Format:**
- `idx`: Position index (1-24), unique identifier for each GRA position
- `house_id`: House identifier (1-21), shared by positions at the same house
- Candidate preferences use `h1, h2, ..., h21` columns indexed by `house_id`

### 9. Next Steps

To improve fill rate, consider:
1. Review unfilled positions - why no mutual matches?
2. Adjust weight parameter (currently 1.0)
3. Relax ranking constraints (currently rejects rank >= 5)
4. Manual matching for remaining positions
5. Second round with remaining candidates

---

**Generated**: March 2, 2026  
**Solver**: PuLP/CBC (free, open-source)  
**Algorithm**: Integer Linear Programming with branch-and-bound  
**Solve time**: < 1 second  
**Status**: Optimal solution found ✓
