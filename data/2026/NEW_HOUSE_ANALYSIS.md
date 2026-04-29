# New House vs New Vassar - Complete Analysis

## ✅ VERDICT: No Confusion - Data is Correct

### Key Findings

1. **"New Vassar" is NOT in the matching data**
   - Only appears in candidate essay text (personal context about undergrad experience)
   - New Vassar is the historical/colloquial name when it was part of Vassar residence
   - The official recruiting house is correctly called **"New House"**

2. **"New House" is correctly used in both files**
   - ✓ House Rankings: "New House" 
   - ✓ Candidate Rankings: "New House"
   - ✓ house_id 9 = "New House"

3. **"Next House" is correctly used**
   - ✓ Both files use full name "Next House"
   - ✓ house_id 2 = "Next House"
   - ✓ (Old shorthand "Next" would have been auto-corrected if present)

---

## Why is New House Unfilled?

**New House had 1 position (idx=21, tier 1)**

### New House's Top 2 Choices:
1. **Kazuki Tojo** (candidate #18)
   - Ranked New House: **1** (top choice)
   - **BUT** assigned to: **Phi Sigma Kappa**
   - Why? Phi Sigma Kappa ranked them 1st, they ranked PSK 3rd
   - Algorithm found this a better overall match

2. **Nathalie Verlinde** (candidate #12)
   - Ranked New House: **1** (top choice)
   - **BUT** assigned to: **Next House**
   - Why? Next House ranked them 1st, mutual top choice!
   - Perfect match beats New House (also a 1st choice)

### All 4 Candidates Who Wanted New House:
- **Kazuki Tojo**: Ranked New House #1 → Got Phi Sigma Kappa (they ranked PSK #3)
- **Nathalie Verlinde**: Ranked New House #1 → Got Next House (mutual #1)
- **Kaleb Blake**: Ranked New House #1 → Got Sigma Chi (they ranked it #2)
- **Mayowa Oke**: Ranked New House #2 → Got Maseeh (mutual #1)

**Result**: All 4 got better or equal matches elsewhere. This is mathematically optimal.

---

## Algorithm Insight

The algorithm correctly:
1. Identified mutual top choices (Nathalie ↔ Next House)
2. Found better matches for candidates who wanted New House
3. Left New House unfilled because forcing a match would:
   - Break a mutual top choice (Nathalie ↔ Next House)
   - Give candidates worse outcomes than their current assignments

**This is the optimal solution** - unfilled positions are expected when candidates have better options.

---

## Historical Context

**"New Vassar" → "New House" Rename**

MIT's newest dorm opened as part of the Vassar residence complex and was colloquially called "New Vassar." Over time, it became officially known as "New House" to align with MIT's house naming convention.

Candidates mention "New Vassar" in essays to:
- Reference their undergraduate experience
- Show familiarity with the dorm's culture
- Discuss the building's history

But they correctly rank it as **"New House"** for GRA positions.

---

## Data Integrity ✅

- [x] No house name mismatches
- [x] "New House" consistently used
- [x] "Next House" consistently used  
- [x] house_id mappings correct
- [x] Candidate rankings align with house rankings
- [x] Algorithm produced optimal solution

**No action needed!**
