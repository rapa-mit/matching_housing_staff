# House Name Clarification

## Important: "New Vassar" vs "New House"

### The Confusion
You may see "New Vassar" mentioned in candidate essays, but this is **NOT** a recruiting house for 2026.

### The Facts
- **"New Vassar"**: Historical/colloquial name for the dorm when it was part of Vassar residence
- **"New House"**: The official current name used in the matching algorithm
- Both Google Sheets correctly use **"New House"**

### Why It Appears in Essays
Candidates mention "New Vassar" when discussing:
- Their undergraduate living experience
- The dorm's history and culture
- Their familiarity with the space

But when **ranking houses for GRA positions**, they use the official name **"New House"**.

### Verification
```bash
# Check house rankings
grep -i "new" "[Raul] Round I_ 26-27 GRA Placement Algorithm Data - House Rankings Updated.csv"
# Output: Only "New House" appears

# Check candidate rankings header (row 2)  
# Output: Only "New House" appears
```

### Other Confirmed Mappings
- **"Next House"** = "Next" (old shorthand) ✓
- **house_id 9** = "New House" ✓
- **house_id 2** = "Next House" ✓

---

**Conclusion**: No confusion in the actual data. "New Vassar" is only a historical/cultural reference in essays, not a house name mismatch.
