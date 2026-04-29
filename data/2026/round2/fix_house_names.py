#!/usr/bin/env python3
"""
Fix house name mismatches in the Round II Google Sheets CSV files.

This is the Round 2 counterpart of data/2026/fix_house_names.py.
It looks for files named:
  - [Raul] Round II_*House Rankings*.csv
  - [Raul] Round II_*Candidate Rankings*.csv
inside the directory containing this script (data/2026/round2/).

If you copy/edit the CSV filenames, just adjust HOUSE_FILE_GLOB /
CANDIDATE_FILE_GLOB below.
"""

import glob
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

# Glob patterns. Round II files are expected to be exported from the same
# Google Sheets workflow as Round I, with "Round II_" in the name.
HOUSE_FILE_GLOB = os.path.join(HERE, "*Round II*House Rankings*.csv")
CANDIDATE_FILE_GLOB = os.path.join(HERE, "*Round II*Candidate Rankings*.csv")

# Same name corrections as Round I.  Update if Round II introduces new spellings.
CORRECTIONS = {
    'house_file': {
        'Burton Connor': 'Burton-Conner',
        'Next': 'Next House',
    },
    'candidate_file': {},
}


def find_unique(glob_pattern, label):
    matches = sorted(glob.glob(glob_pattern))
    if not matches:
        print(f"ERROR: No {label} CSV found matching: {glob_pattern}")
        print("  Place the Round II Google Sheets export in this directory.")
        sys.exit(1)
    if len(matches) > 1:
        print(f"ERROR: Multiple {label} CSVs found:")
        for m in matches:
            print(f"   {m}")
        print("  Keep only the most recent and remove the others.")
        sys.exit(1)
    return matches[0]


def main():
    print("=" * 70)
    print("FIXING HOUSE NAME MISMATCHES (ROUND II)")
    print("=" * 70)

    house_file = find_unique(HOUSE_FILE_GLOB, "House Rankings")
    candidate_file = find_unique(CANDIDATE_FILE_GLOB, "Candidate Rankings")

    print(f"\nUsing files:")
    print(f"  Houses:     {house_file}")
    print(f"  Candidates: {candidate_file}")

    # ---- House rankings -------------------------------------------------
    print("\n1. Fixing house rankings file...")
    house_df = pd.read_csv(house_file)
    changes = 0
    for old_name, new_name in CORRECTIONS['house_file'].items():
        mask = house_df['house'] == old_name
        count = int(mask.sum())
        if count > 0:
            house_df.loc[mask, 'house'] = new_name
            changes += count
            print(f"   ✓ Changed '{old_name}' → '{new_name}' ({count} row(s))")
    if changes > 0:
        house_df.to_csv(house_file, index=False)
        print(f"   ✓ Saved {house_file}")
    else:
        print("   No changes needed")

    # ---- Candidate rankings (header on row 2) --------------------------
    print("\n2. Checking candidate rankings file...")
    candidate_raw = pd.read_csv(candidate_file, header=None)
    house_row = 1  # row 2, 0-indexed
    changes = 0
    for col_idx in range(3, len(candidate_raw.columns)):
        house_name = candidate_raw.iloc[house_row, col_idx]
        if pd.notna(house_name):
            name_str = str(house_name).strip()
            if name_str in CORRECTIONS['candidate_file']:
                new_name = CORRECTIONS['candidate_file'][name_str]
                candidate_raw.iloc[house_row, col_idx] = new_name
                changes += 1
                print(f"   ✓ Changed '{name_str}' → '{new_name}'")
    if changes > 0:
        candidate_raw.to_csv(candidate_file, index=False, header=False)
        print(f"   ✓ Saved {candidate_file}")
    else:
        print("   No changes needed")

    print("\n" + "=" * 70)
    print("✓ House names fixed!")
    print("=" * 70)
    print("\nNext step:")
    print("  python3 data/2026/round2/convert_round2_data.py")
    print("=" * 70)


if __name__ == '__main__':
    main()
