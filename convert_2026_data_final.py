#!/usr/bin/env python3
"""
Convert 2026 Google Sheets data to algorithm input format
Ensures house names match between candidate and house rankings
"""

import pandas as pd
import numpy as np
import sys

def normalize_house_name(name):
    """Normalize house name for matching"""
    if pd.isna(name):
        return None
    name = str(name).strip()
    # Handle common variations
    if name in ['Next', 'Next House']:
        return 'Next House'
    if name in ['New House', 'New Vassar']:
        return 'New Vassar'
    return name

def extract_house_names(candidate_file, house_file):
    """Extract and normalize house names from both files"""
    # Read candidate rankings - house names are in row 2 (index 1), starting at column D (index 3)
    cand_df = pd.read_csv(candidate_file, header=None, nrows=2)
    cand_houses_raw = cand_df.iloc[1, 3:].tolist()
    cand_houses = [normalize_house_name(h) for h in cand_houses_raw if normalize_house_name(h)]
    
    # Read house rankings - house names are in column C (index 2), starting at row 2 (skip header row)
    house_df = pd.read_csv(house_file, header=None)
    house_houses_raw = house_df.iloc[1:, 2].tolist()
    house_houses = [normalize_house_name(h) for h in house_houses_raw if normalize_house_name(h)]
    
    return cand_houses, house_houses

def main():
    cand_file = 'data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - Candidate Rankings Updated.csv'
    house_file = 'data/2026/[Raul] Round I_ 26-27 GRA Placement Algorithm Data - House Rankings Updated.csv'
    
    print("=" * 80)
    print("Converting 2026 Google Sheets Data to Algorithm Format")
    print("=" * 80)
    
    # First, check house name consistency
    print("\n1. Checking house name consistency...")
    cand_houses, house_houses = extract_house_names(cand_file, house_file)
    
    print(f"\nHouses in candidate rankings ({len(cand_houses)}):")
    for i, h in enumerate(cand_houses, 1):
        print(f"  {i:2d}. {h}")
    
    print(f"\nHouses in house rankings ({len(house_houses)}):")
    for i, h in enumerate(house_houses, 1):
        print(f"  {i:2d}. {h}")
    
    # Find mismatches
    cand_set = set(cand_houses)
    house_set = set(house_houses)
    
    only_in_cand = cand_set - house_set
    only_in_house = house_set - cand_set
    
    if only_in_cand:
        print(f"\n⚠️  Houses only in candidate rankings: {only_in_cand}")
    if only_in_house:
        print(f"\n⚠️  Houses only in house rankings: {only_in_house}")
    
    if only_in_cand:
        print(f"\n⚠️  WARNING: These houses in candidate rankings have no open positions:")
        for h in sorted(only_in_cand):
            print(f"     - {h}")
        print("     (This is OK - candidates can rank houses without openings)")
    
    if only_in_house:
        print(f"\n⚠️  WARNING: These houses have positions but weren't listed for candidates:")
        for h in sorted(only_in_house):
            print(f"     - {h}")
    
    # Create a unified house list that includes ALL houses (from both files)
    # Use candidate rankings order first, then add any houses only in house rankings
    houses = cand_houses.copy()
    for h in house_houses:
        if h not in houses:
            houses.append(h)
    
    num_houses = len(houses)
    print(f"\n✓ Total unique houses: {num_houses}")
    
    # Read candidate rankings
    print(f"\n2. Processing candidate rankings...")
    # Get actual candidate data (skip first 2 header rows)
    cand_df = pd.read_csv(cand_file, skiprows=2, header=None)
    
    # Columns: 0=ID, 1=Name, 2=Email, 3+=House rankings (in order of cand_houses)
    candidates = []
    for idx, row in cand_df.iterrows():
        cand_id = row[0]
        name = row[1]
        if pd.isna(name):
            continue
        
        # Get rankings for each house in cand_houses order
        cand_rankings_dict = {}
        for i, house in enumerate(cand_houses):
            rank_val = row[3+i]
            # Convert to integer, handle missing values (treat as rank 5 = reject)
            rank = int(rank_val) if pd.notna(rank_val) and str(rank_val).strip() != '' else 5
            cand_rankings_dict[house] = rank
        
        # Now create full rankings list in the order of 'houses' (which may include houses not in cand_houses)
        rankings = []
        for house in houses:
            if house in cand_rankings_dict:
                rankings.append(cand_rankings_dict[house])
            else:
                rankings.append(5)  # Candidate didn't rank this house (reject)
        
        candidates.append([idx+1, name] + rankings)
    
    print(f"   Found {len(candidates)} candidates")
    
    # Create candidate preference file
    cand_output = pd.DataFrame(candidates, columns=['idx', 'Name'] + houses)
    cand_output.to_csv('data/2026/a_candidate_pref.csv', index=False)
    print(f"   Saved to: data/2026/a_candidate_pref.csv")
    
    # Read house rankings
    print(f"\n3. Processing house rankings...")
    house_df = pd.read_csv(house_file)
    
    # Create a mapping from candidate names to IDs
    name_to_id = {}
    for idx, cand in enumerate(candidates, 1):
        name_to_id[cand[1].strip()] = idx
    
    # Columns: idx, house_id, house, tier, r1-r7, then candidate names in unnamed columns
    house_data = []
    position_id = 1
    
    for _, row in house_df.iterrows():
        house_name = normalize_house_name(row['house'])
        if not house_name or house_name not in houses:
            continue
        
        tier = row['tier']
        if pd.isna(tier):
            tier = 1
        tier = int(tier)
        
        # Get candidate names from the unnamed columns (starting around column 11)
        # These are ranked in order of preference
        ranked_names = []
        for col in house_df.columns:
            if 'Unnamed' in col or col.startswith('r'):
                val = row[col]
                if pd.notna(val) and str(val).strip() and 'VACANCY' not in str(val).upper():
                    ranked_names.append(str(val).strip())
        
        # Convert names to candidate IDs
        ranked_ids = []
        for name in ranked_names:
            if name in name_to_id:
                ranked_ids.append(name_to_id[name])
            else:
                print(f"   WARNING: House '{house_name}' ranked candidate '{name}' but name not found")
        
        # Pad with zeros if needed to match number of candidates
        while len(ranked_ids) < len(candidates):
            ranked_ids.append(0)
        
        house_data.append([position_id, house_name, tier, houses.index(house_name)+1] + ranked_ids)
        position_id += 1
    
    print(f"   Found {len(house_data)} houses/positions")
    
    # Create house preference file
    col_names = ['idx', 'house', 'tier', 'house_id'] + [f'cand_{i+1}' for i in range(len(candidates))]
    house_output = pd.DataFrame(house_data, columns=col_names)
    house_output.to_csv('data/2026/a_house_pref.csv', index=False)
    print(f"   Saved to: data/2026/a_house_pref.csv")
    
    # Update symlinks
    print(f"\n4. Updating symbolic links...")
    import os
    os.chdir('data')
    
    # Remove old symlinks if they exist
    for f in ['a_candidate_pref.csv', 'a_house_pref.csv']:
        if os.path.exists(f) or os.path.islink(f):
            os.remove(f)
    
    # Create new symlinks
    os.symlink('2026/a_candidate_pref.csv', 'a_candidate_pref.csv')
    os.symlink('2026/a_house_pref.csv', 'a_house_pref.csv')
    
    print("   ✓ Created symlinks: data/a_candidate_pref.csv -> 2026/a_candidate_pref.csv")
    print("   ✓ Created symlinks: data/a_house_pref.csv -> 2026/a_house_pref.csv")
    
    print("\n" + "=" * 80)
    print("✓ Conversion complete!")
    print("=" * 80)
    print("\nYou can now run the matching algorithm:")
    print("  ./model_pulp.py")
    print("  ./model_ortools.py")
    print("  ./model_gurobi.py")
    print()
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
