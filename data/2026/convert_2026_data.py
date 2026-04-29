#!/usr/bin/env python3
"""
Convert 2026 Google Sheets data to matching format

CRITICAL: House names must match EXACTLY between the two sheets!
- House Rankings: Column C (house), starting row 2
- Candidate Rankings: Row 2, starting column D

The converter will:
1. Validate house name consistency between sheets
2. Report any mismatches and refuse to convert
3. Only proceed if all house names match
"""

import pandas as pd
import numpy as np
import sys

house_file = "/home/rapa/Dropbox (MIT)/mccormick/tools/matching_housing_staff/data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - House Rankings Updated.csv"
candidate_file = "/home/rapa/Dropbox (MIT)/mccormick/tools/matching_housing_staff/data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - Candidate Rankings Updated.csv"

print("="*70)
print("CONVERTING 2026 DATA - WITH HOUSE NAME VALIDATION")
print("="*70)

# Load house rankings
print("\n1. Loading house rankings...")
house_df = pd.read_csv(house_file)
print(f"   Found {len(house_df)} positions")

# Load candidate rankings header rows
print("\n2. Loading candidate rankings...")
candidate_raw = pd.read_csv(candidate_file, header=None, nrows=2)

# Get all house columns from candidate sheet
# Row 0 has house IDs (but only for first ~13 houses)  
# Row 1 has house names (starting column 3/D)
candidate_houses = []
for col_idx in range(3, len(candidate_raw.columns)):
    hname = candidate_raw.iloc[1, col_idx]
    if pd.notna(hname) and str(hname).strip() != '':
        candidate_houses.append(str(hname).strip())

print(f"   Found {len(candidate_houses)} houses in candidate sheet")

# Get unique house names from house rankings (column C/3)
house_ranking_houses = sorted(set(house_df['house'].str.strip()))
print(f"   Found {len(house_ranking_houses)} unique houses in house rankings")

# VALIDATE: Check for exact matches
print("\n3. VALIDATING HOUSE NAME CONSISTENCY...")
print("="*70)

mismatches = []
in_house_not_candidate = []
in_candidate_not_house = []

for house in house_ranking_houses:
    if house not in candidate_houses:
        in_house_not_candidate.append(house)

for house in candidate_houses:
    if house not in house_ranking_houses:
        in_candidate_not_house.append(house)

# Report mismatches
validation_failed = False

if in_house_not_candidate:
    validation_failed = True
    print("\n❌ CRITICAL: Houses in HOUSE RANKINGS but NOT in CANDIDATE RANKINGS:")
    for house in in_house_not_candidate:
        # Try to find close matches
        close = [h for h in candidate_houses if house.lower() in h.lower() or h.lower() in house.lower()]
        if close:
            print(f"   '{house}' → Possible match: {close}")
        else:
            print(f"   '{house}' → NO CLOSE MATCH")
        mismatches.append(('house_only', house, close))

if in_candidate_not_house:
    print("\n⚠️  INFO: Houses in CANDIDATE RANKINGS but NOT in HOUSE RANKINGS:")
    print("   (These houses are not recruiting this year, but candidates can still rank them)")
    for house in in_candidate_not_house:
        print(f"   '{house}'")

if validation_failed:
    print("\n" + "="*70)
    print("❌ VALIDATION FAILED - HOUSE NAMES DON'T MATCH!")
    print("="*70)
    print("\nPlease fix the Google Sheets to ensure house names match exactly:")
    print("  • House Rankings: Column C (house), rows 2+")
    print("  • Candidate Rankings: Row 2, columns D+")
    print("\nSuggested fixes:")
    for mtype, house, close in mismatches:
        if close and mtype == 'house_only':
            print(f"  • Change '{house}' to '{close[0]}'")
    print("\nConversion ABORTED.")
    sys.exit(1)

print("\n✓ All house names match!")
print("="*70)

# Now build the house_name_to_id mapping
print("\n4. Building house ID mapping...")
house_name_to_id = {}
next_id = 15  # Start from 15 for houses without explicit IDs

for col_idx in range(3, len(candidate_raw.columns)):
    hid = candidate_raw.iloc[0, col_idx]
    hname = candidate_raw.iloc[1, col_idx]
    
    if pd.notna(hname) and str(hname).strip() != '':
        hname_clean = str(hname).strip()
        
        # Only include houses that are in house rankings
        if hname_clean in house_ranking_houses:
            if pd.notna(hid):
                house_name_to_id[hname_clean] = int(hid)
            else:
                # Assign a new ID for houses missing IDs in row 0
                house_name_to_id[hname_clean] = next_id
                next_id += 1

print(f"   House name to ID mapping:")
for name, hid in sorted(house_name_to_id.items(), key=lambda x: x[1]):
    print(f"     {hid:2d}: {name}")

# Load actual candidate data (skip first 2 rows)
print("\n5. Loading candidate data...")
candidate_df = pd.read_csv(candidate_file, skiprows=[0])
candidate_df = candidate_df[candidate_df['Name'].notna()]  # Remove empty rows
print(f"   Found {len(candidate_df)} candidates")

# Build candidate name -> idx mapping
candidate_names = candidate_df['Name'].tolist()
candidate_name_to_idx = {name: i+1 for i, name in enumerate(candidate_names)}

# Convert house rankings
print("\n6. Converting house position rankings...")
house_output = []

for pos_idx, row in house_df.iterrows():
    pos_id = pos_idx + 1  # Position index (1-based)
    house_name = row['house'].strip()
    tier = row['tier']
    
    # Get the house_id for this house name (validated, so it must exist)
    house_id = house_name_to_id[house_name]
    
    # Get candidate rankings from columns 12 onwards
    rankings = []
    for col_idx in range(12, len(row)):
        candidate_name = row.iloc[col_idx]
        if pd.notna(candidate_name) and candidate_name != '' and not str(candidate_name).startswith('VACANCY'):
            candidate_name = str(candidate_name).strip()
            if candidate_name in candidate_name_to_idx:
                rankings.append(candidate_name_to_idx[candidate_name])
    
    # Pad with zeros
    while len(rankings) < 10:
        rankings.append(0)
    
    house_output.append([pos_id, house_id, house_name, tier] + rankings[:10])

house_output_df = pd.DataFrame(house_output, 
                                columns=['idx', 'house_id', 'house', 'tier'] + 
                                        [f'r{i}' for i in range(1, 11)])

print(f"   Created {len(house_output_df)} position rows")
print(f"   Unique houses: {house_output_df['house_id'].nunique()}")

# Convert candidate rankings
print("\n7. Converting candidate rankings...")
# House columns in candidate sheet (skip Candidate ID, Name, Email)
# Only use houses that are in our validated mapping
house_cols = [col for col in candidate_df.columns[3:] if col.strip() in house_name_to_id]

candidate_output = []
for idx, row in candidate_df.iterrows():
    if pd.isna(row['Name']):
        continue
        
    candidate_idx = idx + 1
    candidate_name = row['Name']
    
    # Build rankings array indexed by house_id
    # Initialize all house IDs with rank 5 (unranked)
    max_house_id = max(house_output_df['house_id'])
    rankings_by_id = [5] * (max_house_id + 1)  # Index 0 unused, 1-max_house_id
    
    # Fill in actual rankings from candidate sheet
    for house_col in house_cols:
        if house_col in row.index:
            rank = row[house_col]
            house_name = house_col.strip()
            
            if house_name in house_name_to_id:
                h_id = house_name_to_id[house_name]
                if pd.notna(rank) and rank != '':
                    try:
                        rankings_by_id[h_id] = int(rank)
                    except:
                        rankings_by_id[h_id] = 5
    
    # Output: Name, idx, then rankings for house_id 1,2,3,...
    candidate_output.append([candidate_name, candidate_idx] + rankings_by_id[1:])

# Create column names: Name, idx, h1, h2, ..., h{max_house_id}
house_columns = ['Name', 'idx'] + [f'h{i}' for i in range(1, max_house_id + 1)]
candidate_output_df = pd.DataFrame(candidate_output, columns=house_columns)

print(f"   Created {len(candidate_output_df)} candidate rows")
print(f"   House columns: {max_house_id}")

# Save outputs
print("\n8. Saving converted files...")
output_dir = "/home/rapa/Dropbox (MIT)/mccormick/tools/matching_housing_staff/data/2026"
house_output_df.to_csv(f"{output_dir}/a_house_pref.csv", index=False)
candidate_output_df.to_csv(f"{output_dir}/a_candidate_pref.csv", index=False)

print(f"   ✓ Saved: {output_dir}/a_house_pref.csv")
print(f"   ✓ Saved: {output_dir}/a_candidate_pref.csv")

# Display summary
print("\n" + "="*70)
print("CONVERSION SUMMARY")
print("="*70)
print(f"Positions: {len(house_output_df)}")
print(f"Unique Houses: {house_output_df['house_id'].nunique()}")
print(f"Candidates: {len(candidate_output_df)}")
print(f"All house names validated and consistent ✓")

print(f"\nPositions per house:")
for house_name, count in house_output_df.groupby('house').size().items():
    print(f"  {house_name}: {count} position(s)")
print(f"\nHouse rankings preview:")
print(house_output_df[['idx', 'house_id', 'house', 'tier', 'r1', 'r2', 'r3']].head(10))
print(f"\nCandidate rankings preview:")
preview_cols = ['Name', 'idx'] + [f'h{i}' for i in range(1, min(11, max_house_id+1))]
print(candidate_output_df[preview_cols].head())
print("\n✓ Conversion complete with proper house_id mapping!")
print("="*70)



