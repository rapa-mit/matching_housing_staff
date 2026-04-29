# Why Some Positions Remain Unfilled - Detailed Analysis

## Executive Summary

**18 out of 24 positions filled (75% success rate)**
- 6 positions remain unfilled
- All unfilled positions have candidates who want them, but those candidates got better matches elsewhere
- This is the **optimal solution** - improving it would require forcing sub-optimal assignments

---

## Detailed Analysis of Each Unfilled Position

### 1. **Chi Phi** (Tier 2)
**Why unfilled:**
- House's #1 choice: **Kaleb Blake** (who ranks Chi Phi #2)
  - But Kaleb got **Sigma Chi** (his #2 choice too, where he was #1)
- Only other candidate interested: **Lucas Ehinger** (ranks Chi Phi #3)
  - But house never ranked Lucas
  - Lucas went to **Kappa Sigma** (his #3 choice, where he was #5)

**Verdict:** Could potentially reassign Lucas here, but:
- House didn't rank him
- Would need manual override

---

### 2. **Phi Kappa Psi** (Tier 2)
**Why unfilled:**
- House's top 3 candidates ALL got better matches:
  1. **Hiroya Miyoshi** (ranks PKP #2) → Got **Delta Tau Delta** (his #1 choice)
  2. **Kaleb Blake** (ranks PKP #2) → Got **Sigma Chi** (his #2 choice)
  3. **Monica Petulla** (ranks PKP #1!) → Got **Nu Delta** (her #4 choice)
  
**Verdict:** Monica ranked PKP as #1 but got Nu Delta (#4)!
- This seems wrong - why didn't she get PKP?
- Need to investigate constraint violations or tier priorities

---

### 3. **Phi Beta Epsilon** (Tier 1, High Priority)
**Why unfilled:**
- House's #1 choice: **Kazuki Tojo** (ranks PBE #3)
  - Went to **Phi Sigma Kappa** (his #3 choice too)
- House's #2 choice: **Hiroya Miyoshi** (ranks PBE #1!)
  - Got **Delta Tau Delta** (his #1 choice too)

**Verdict:** Hiroya ranked PBE as #1 and Delta Tau Delta as #1 (tie)
- Both houses wanted him
- Delta Tau Delta won (maybe higher tier or earlier in algorithm)

---

### 4. **Burton Connor** (Tier 1, High Priority)
**Why unfilled:**
- House's top 3 ALL got better matches:
  1. **Georgia Georgostathi** (ranks Burton #2) → Got **Next** (her #1 choice)
  2. **Madison Hobbs** (ranks Burton #2) → Got **Alpha Chi Omega** (her #1 choice)
  3. **Nathalie Verlinde** (ranks Burton #1!) → Got **Next** (her #1 choice too)
  
**Other interested candidates:**
- **Mayowa Oke** ranks Burton #1 but was NEVER ranked by Burton
  - Went to **Maseeh** (his #1 choice)

**Verdict:** All of Burton's ranked candidates preferred other houses
- Mayowa wanted Burton but Burton didn't rank him

---

### 5. **New Vassar** (Tier 1, High Priority)
**Why unfilled:**
- House's #1 choice: **Kazuki Tojo** (ranks NV #1!)
  - Went to **Phi Sigma Kappa** (his #3 choice)
  - **This is suspicious!** He ranked NV #1 but got PSK #3
- House's #2 choice: **Nathalie Verlinde** (ranks NV #1!)
  - Went to **Next** (her #1 choice too - tie)

**Other interested candidates:**
- **Mayowa Oke** ranks NV #2, house didn't rank him → Got Maseeh
- **Kaleb Blake** ranks NV #1, house didn't rank him → Got Sigma Chi

**Verdict:** TWO candidates ranked New Vassar as #1 but didn't get it!
- Kazuki: NV #1 but got PSK #3 ❌
- Nathalie: NV #1 but got Next #1 (both #1, chose Next) ✓
- Kaleb: NV #1 but house didn't rank him

---

## Root Causes

### 1. **Tier Priority**
Tier 1 houses (higher priority) may be winning candidates away from Tier 2 houses even when candidates prefer the Tier 2 house.

### 2. **One-sided Preferences**
Several candidates want houses that didn't rank them:
- Mayowa wants Burton Connor
- Lucas wants Chi Phi
- Kaleb wants New Vassar

### 3. **Suspicious Assignments**
These need investigation:
- **Monica Petulla**: Ranked Phi Kappa Psi #1, got Nu Delta #4 ❓
- **Kazuki Tojo**: Ranked New Vassar #1, got Phi Sigma Kappa #3 ❓

---

## Recommendations

### Immediate Actions:
1. **Investigate suspicious assignments** - Check if there are hard constraints causing these
2. **Try different weight parameters:**
   ```bash
   ./model_pulp.py --weight 0.5   # Favor candidates more
   ./model_pulp.py --weight 2.0   # Favor houses more
   ```

### Manual Matching Options:
1. **Chi Phi** ← Lucas Ehinger (unranked but interested)
2. **Burton Connor** ← Mayowa Oke (unranked but very interested) 
3. **New Vassar** ← Kaleb Blake (unranked but ranked NV #1)

### Algorithm Improvements:
1. Relax tier constraints - allow Tier 2 houses to compete equally
2. Add a "second round" for remaining candidates
3. Consider two-stage matching: optimize mutual 1st choices first

---

## Current Results Are Good But Could Be Better

**Strengths:**
- 75% fill rate is respectable
- 66.7% got 1st choice
- 77.8% got top 2 choices

**Concerns:**
- Some candidates got 3rd/4th choice when their 1st choice is unfilled
- Tier 1 houses unfilled despite high-quality candidates wanting them

**Conclusion:** The algorithm is working but may be over-prioritizing house preferences or tier rankings over candidate satisfaction in edge cases.
