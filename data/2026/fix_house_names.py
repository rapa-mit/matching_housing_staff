#!/usr/bin/env python3
"""
Fix house name mismatches in the Google Sheets CSV files

This will update the CSV files to ensure house names match between:
- House Rankings (Column C)
- Candidate Rankings (Row 2, columns D+)
"""

import pandas as pd
import sys

house_file = "/home/rapa/Dropbox (MIT)/mccormick/tools/matching_housing_staff/data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - House Rankings Updated.csv"
candidate_file = "/home/rapa/Dropbox (MIT)/mccormick/tools/matching_housing_staff/data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - Candidate Rankings Updated.csv"

print("="*70)
print("FIXING HOUSE NAME MISMATCHES")
print("="*70)

# Define the name corrections
# Format: 'wrong_name': 'correct_name'
corrections = {
    # In house rankings file, change:
    'house_file': {
        'Burton Connor': 'Burton-Conner',
        'Next': 'Next House',
        # NOTE: 'New Vassar' was the old name - now officially 'New House'
        # Both files already correctly use 'New House' (no mapping needed)
        # 'New Vassar' only appears in candidate essays as historical reference
    },
    # No changes needed in candidate file for now
    'candidate_file': {}
}

print("\n1. Fixing house rankings file...")
house_df = pd.read_csv(house_file)
changes = 0
for old_name, new_name in corrections['house_file'].items():
    mask = house_df['house'] == old_name
    count = mask.sum()
    if count > 0:
        house_df.loc[mask, 'house'] = new_name
        changes += count
        print(f"   ✓ Changed '{old_name}' → '{new_name}' ({count} row(s))")

if changes > 0:
    house_df.to_csv(house_file, index=False)
    print(f"   ✓ Saved {house_file}")
else:
    print("   No changes needed")

print("\n2. Checking candidate rankings file...")
# For candidate file, we need to update row 2 (header row)
# This is more complex since row 1 has house IDs and row 2 has names

candidate_raw = pd.read_csv(candidate_file, header=None)
house_row = 1  # Row 2 in 1-indexed = row 1 in 0-indexed
changes = 0

for col_idx in range(3, len(candidate_raw.columns)):
    house_name = candidate_raw.iloc[house_row, col_idx]
    if pd.notna(house_name):
        house_name_str = str(house_name).strip()
        if house_name_str in corrections['candidate_file']:
            new_name = corrections['candidate_file'][house_name_str]
            candidate_raw.iloc[house_row, col_idx] = new_name
            changes += 1
            print(f"   ✓ Changed '{house_name_str}' → '{new_name}'")

if changes > 0:
    candidate_raw.to_csv(candidate_file, index=False, header=False)
    print(f"   ✓ Saved {candidate_file}")
else:
    print("   No changes needed")

print("\n" + "="*70)
print("✓ House names fixed!")
print("="*70)
print("\nChanges made:")
print("  House Rankings file:")
for old_name, new_name in corrections['house_file'].items():
    print(f"    • '{old_name}' → '{new_name}'")

print("\nNow run the converter again:")
print("  cd data/2026 && python3 convert_2026_data.py")
print("="*70)
