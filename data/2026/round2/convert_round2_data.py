#!/usr/bin/env python3
"""
Convert Round II Google Sheets data to matching format (2026 cycle).

Round II uses a *different* sheet layout than Round I:

  House Rankings sheet (same as Round I-ish):
    columns: status, house, tier, r1..r7, then candidate-name columns
    one row per position

  Candidate Rankings sheet (NEW LAYOUT - form responses):
    single header row:
      First Name, Last Name, Full Name,
      <HOUSE_1>, <HOUSE_2>, ..., <HOUSE_N>,
      <free-text comments column>
    one row per candidate
    house names mix uppercase (dorms: "BURTON CONNER", "MACGREGOR", ...) and
    Title Case (FSILGs: "Beta Theta Pi", "Chi Phi", ...)
    no candidate ID column, no house ID row

This script:
  1. auto-discovers the Round II CSV files in this directory
  2. normalizes candidate-sheet house names to canonical (Title Case) form
  3. validates that house names match between the two sheets
  4. writes:
       data/2026/round2/a_house_pref.csv
       data/2026/round2/a_candidate_pref.csv
"""

import glob
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

HOUSE_FILE_GLOB = os.path.join(HERE, "*Round II*House Rankings*.csv")
CANDIDATE_FILE_GLOB = os.path.join(HERE, "*Round II*Candidate Rankings*.csv")

# Identity columns to skip in the candidate sheet (everything else, except the
# trailing free-text comments column, is treated as a house ranking column).
IDENTITY_COLUMNS = {'First Name', 'Last Name', 'Full Name',
                    'Email', 'Email Address', 'Timestamp'}

# Map UPPERCASE dorm names (as used in the candidate form) to the canonical
# Title-Case form used in the house rankings sheet. FSILGs already use Title
# Case in both sheets so they don't need an entry here.
DORM_NAME_NORMALIZATION = {
    'BURTON CONNER': 'Burton-Conner',
    'EAST CAMPUS':   'East Campus',
    'MASEEH':        'Maseeh',
    'MACGREGOR':     'MacGregor',
    'NEW VASSAR':    'New Vassar',
    'SIMMONS':       'Simmons',
    'NEW HOUSE':     'New House',
    'NEXT HOUSE':    'Next House',
    'BAKER':         'Baker',
    'MCCORMICK':     'McCormick',
    'RANDOM':        'Random',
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


def normalize_house_name(name, known_houses):
    """Return the canonical form of `name` used in the house rankings sheet.

    Strategy:
      1. exact match against known_houses
      2. explicit DORM_NAME_NORMALIZATION mapping
      3. case-insensitive match against known_houses
      4. otherwise return the stripped input as-is.
    """
    s = str(name).strip()
    if s in known_houses:
        return s
    if s in DORM_NAME_NORMALIZATION and DORM_NAME_NORMALIZATION[s] in known_houses:
        return DORM_NAME_NORMALIZATION[s]
    lower_map = {h.lower(): h for h in known_houses}
    if s.lower() in lower_map:
        return lower_map[s.lower()]
    return s


def is_likely_house_column(col_name):
    """Heuristic: real house columns are short-ish and not the long
    free-text feedback column added by the Google Form."""
    if col_name in IDENTITY_COLUMNS:
        return False
    # Google Form free-text question titles can be very long.
    if len(col_name) > 60:
        return False
    return True


def main():
    print("=" * 70)
    print("CONVERTING ROUND II 2026 DATA - WITH HOUSE NAME VALIDATION")
    print("=" * 70)

    house_file = find_unique(HOUSE_FILE_GLOB, "House Rankings")
    candidate_file = find_unique(CANDIDATE_FILE_GLOB, "Candidate Rankings")

    print(f"\nUsing files:")
    print(f"  Houses:     {house_file}")
    print(f"  Candidates: {candidate_file}")

    # ------------------------------------------------------------------
    # 1. House rankings sheet
    # ------------------------------------------------------------------
    print("\n1. Loading house rankings...")
    house_df = pd.read_csv(house_file)
    house_df = house_df[house_df['house'].notna()].reset_index(drop=True)
    house_df['house'] = house_df['house'].astype(str).str.strip()
    print(f"   Found {len(house_df)} positions")

    house_ranking_houses = sorted(set(house_df['house']))
    print(f"   Found {len(house_ranking_houses)} unique houses in house rankings")

    # ------------------------------------------------------------------
    # 2. Candidate rankings sheet (single header row)
    # ------------------------------------------------------------------
    print("\n2. Loading candidate rankings...")
    cand_df = pd.read_csv(candidate_file)

    # Drop empty rows
    if 'Full Name' in cand_df.columns:
        cand_df = cand_df[cand_df['Full Name'].notna()]
    elif 'First Name' in cand_df.columns:
        cand_df = cand_df[cand_df['First Name'].notna()]
    cand_df = cand_df.reset_index(drop=True)
    print(f"   Found {len(cand_df)} candidates")

    # Identify house columns: everything that's not identity and not too long
    raw_house_cols = [c for c in cand_df.columns if is_likely_house_column(c)]
    print(f"   Candidate sheet has {len(raw_house_cols)} candidate-house "
          f"ranking columns")

    # Normalize names against the house-ranking sheet
    col_to_canonical = {}
    for col in raw_house_cols:
        canonical = normalize_house_name(col, house_ranking_houses)
        col_to_canonical[col] = canonical

    candidate_houses_normalized = sorted(set(col_to_canonical.values()))

    # ------------------------------------------------------------------
    # 3. Validate house-name consistency
    # ------------------------------------------------------------------
    print("\n3. VALIDATING HOUSE NAME CONSISTENCY...")
    print("=" * 70)

    in_house_not_candidate = [h for h in house_ranking_houses
                              if h not in candidate_houses_normalized]
    in_candidate_not_house = [h for h in candidate_houses_normalized
                              if h not in house_ranking_houses]

    validation_failed = False
    if in_house_not_candidate:
        validation_failed = True
        print("\n❌ Houses in HOUSE RANKINGS but NOT in CANDIDATE RANKINGS:")
        for h in in_house_not_candidate:
            print(f"   '{h}'")
    if in_candidate_not_house:
        print("\n⚠️  Houses in CANDIDATE RANKINGS but NOT in HOUSE RANKINGS:")
        print("   (Candidates may rank houses that are not recruiting this round)")
        for h in in_candidate_not_house:
            # Find the original raw header for context
            raws = [c for c, v in col_to_canonical.items() if v == h]
            print(f"   '{h}'  (raw column: {raws[0]!r})")

    if validation_failed:
        print("\n" + "=" * 70)
        print("❌ VALIDATION FAILED - HOUSE NAMES DON'T MATCH!")
        print("=" * 70)
        print("\nNormalization mapping used:")
        for raw, canon in col_to_canonical.items():
            mark = '✓' if canon in house_ranking_houses else '✗'
            print(f"   {mark} {raw!r:40s} -> {canon!r}")
        print("\nFix: either add a missing house to one of the sheets, or "
              "update DORM_NAME_NORMALIZATION at the top of this script.")
        sys.exit(1)

    print("\n✓ All house names match!")
    print("=" * 70)

    # ------------------------------------------------------------------
    # 4. Build house_id mapping (sequential, per Round I convention)
    # ------------------------------------------------------------------
    print("\n4. Building house ID mapping...")
    # Use the order houses first appear in the candidate sheet to preserve a
    # stable id assignment.
    house_name_to_id = {}
    next_id = 1
    for col in raw_house_cols:
        canon = col_to_canonical[col]
        if canon in house_ranking_houses and canon not in house_name_to_id:
            house_name_to_id[canon] = next_id
            next_id += 1
    # Any houses present only in the house file (none expected if validation
    # passed, but be defensive)
    for h in house_ranking_houses:
        if h not in house_name_to_id:
            house_name_to_id[h] = next_id
            next_id += 1

    for name, hid in sorted(house_name_to_id.items(), key=lambda x: x[1]):
        print(f"     {hid:2d}: {name}")

    # ------------------------------------------------------------------
    # 5. Candidate name -> idx
    # ------------------------------------------------------------------
    print("\n5. Building candidate index...")
    if 'Full Name' in cand_df.columns:
        candidate_names = cand_df['Full Name'].astype(str).str.strip().tolist()
    else:
        candidate_names = (
            cand_df['First Name'].astype(str).str.strip()
            + ' '
            + cand_df['Last Name'].astype(str).str.strip()
        ).tolist()
    candidate_name_to_idx = {n: i + 1 for i, n in enumerate(candidate_names)}
    print(f"   Indexed {len(candidate_name_to_idx)} candidates")

    # ------------------------------------------------------------------
    # 6. House rankings -> a_house_pref
    # ------------------------------------------------------------------
    print("\n6. Converting house position rankings...")
    # Find the candidate-name columns in the house sheet. Per Round I
    # convention, real candidate columns start at index 12; for Round II we
    # accept any column that is not in the canonical position-metadata set
    # AND occurs after 'tier'.
    metadata_cols = {'status', 'house', 'tier',
                     'r1', 'r2', 'r3', 'r4', 'r5', 'r6', 'r7'}
    # Find candidate columns (everything after the metadata columns)
    cand_name_cols = [c for c in house_df.columns if c not in metadata_cols]

    house_output = []
    for pos_idx, row in house_df.iterrows():
        pos_id = pos_idx + 1
        house_name = row['house']
        tier = row['tier']
        house_id = house_name_to_id[house_name]

        rankings = []
        for col in cand_name_cols:
            cand_name = row[col]
            if pd.notna(cand_name) and str(cand_name).strip() != '' \
                    and not str(cand_name).startswith('VACANCY'):
                cand_name = str(cand_name).strip()
                if cand_name in candidate_name_to_idx:
                    rankings.append(candidate_name_to_idx[cand_name])
                else:
                    print(f"   ⚠️  House '{house_name}' ranks unknown "
                          f"candidate: {cand_name!r}")
        while len(rankings) < 10:
            rankings.append(0)

        house_output.append([pos_id, house_id, house_name, tier]
                            + rankings[:10])

    house_output_df = pd.DataFrame(
        house_output,
        columns=['idx', 'house_id', 'house', 'tier']
                + [f'r{i}' for i in range(1, 11)],
    )
    print(f"   Created {len(house_output_df)} position rows")
    print(f"   Unique houses: {house_output_df['house_id'].nunique()}")

    # ------------------------------------------------------------------
    # 7. Candidate rankings -> a_candidate_pref
    # ------------------------------------------------------------------
    print("\n7. Converting candidate rankings...")
    max_house_id = max(house_output_df['house_id'])

    candidate_output = []
    for idx, row in cand_df.iterrows():
        cand_idx = idx + 1
        cand_name = candidate_names[idx]

        rankings_by_id = [5] * (max_house_id + 1)  # default: rejected
        for col in raw_house_cols:
            canon = col_to_canonical[col]
            if canon not in house_name_to_id:
                continue
            h_id = house_name_to_id[canon]
            val = row[col]
            if pd.notna(val) and str(val).strip() != '':
                try:
                    rankings_by_id[h_id] = int(float(val))
                except (TypeError, ValueError):
                    rankings_by_id[h_id] = 5
        candidate_output.append([cand_name, cand_idx] + rankings_by_id[1:])

    house_columns = ['Name', 'idx'] + [f'h{i}' for i in range(1, max_house_id + 1)]
    candidate_output_df = pd.DataFrame(candidate_output, columns=house_columns)
    print(f"   Created {len(candidate_output_df)} candidate rows")
    print(f"   House columns: {max_house_id}")

    # ------------------------------------------------------------------
    # 8. Save
    # ------------------------------------------------------------------
    print("\n8. Saving converted files...")
    out_house = os.path.join(HERE, 'a_house_pref.csv')
    out_cand = os.path.join(HERE, 'a_candidate_pref.csv')
    house_output_df.to_csv(out_house, index=False)
    candidate_output_df.to_csv(out_cand, index=False)
    print(f"   ✓ Saved: {out_house}")
    print(f"   ✓ Saved: {out_cand}")

    print("\n" + "=" * 70)
    print("CONVERSION SUMMARY (ROUND II)")
    print("=" * 70)
    print(f"Positions:     {len(house_output_df)}")
    print(f"Unique Houses: {house_output_df['house_id'].nunique()}")
    print(f"Candidates:    {len(candidate_output_df)}")
    print("All house names validated and consistent ✓")
    print("\nPositions per house:")
    for house_name, count in house_output_df.groupby('house').size().items():
        print(f"  {house_name}: {count} position(s)")
    print("\nNext step (from repo root):")
    print("  ./run_round2_scenarios.sh")
    print("Or a single run:")
    print("  ./model_pulp.py --data-dir data/2026/round2 "
          "--output result_pulp_r2.csv")
    print("=" * 70)


if __name__ == '__main__':
    main()
