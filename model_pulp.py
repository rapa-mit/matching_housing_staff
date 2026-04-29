#!/usr/bin/env python3
"""
Housing Staff Assignment using PuLP with CBC solver
Most portable open-source solution - works on all platforms

To install: pip install pulp
"""

import os
import pulp
import pandas as pd
import numpy as np


def main(weight=1.0, data_dir='data', output='result_pulp.csv',
         house_file=None, candidate_file=None):
	"""
	Solve the housing staff assignment problem using PuLP with CBC solver.
	
	Args:
		weight: Balance factor between candidate and house preferences.
		        Larger values favor house->candidate preference.
		        Smaller values favor candidate->house preference.
		data_dir: Directory containing a_house_pref.csv and a_candidate_pref.csv.
		          Ignored if house_file/candidate_file are provided.
		output: Path for the result CSV.
		house_file: Explicit path to the house preferences CSV (overrides data_dir).
		candidate_file: Explicit path to the candidate preferences CSV (overrides data_dir).
	"""
	print("=" * 70)
	print("Housing Staff Assignment Problem - PuLP Implementation")
	print("=" * 70)
	
	# Resolve input paths
	if house_file is None:
		house_file = os.path.join(data_dir, 'a_house_pref.csv')
	if candidate_file is None:
		candidate_file = os.path.join(data_dir, 'a_candidate_pref.csv')
	
	print(f"\nInput files:")
	print(f"  Houses:     {house_file}")
	print(f"  Candidates: {candidate_file}")
	print(f"  Output:     {output}")
	
	# Read data
	try:
		dorms = pd.read_csv(house_file)
		gras = pd.read_csv(candidate_file)
	except FileNotFoundError as e:
		print(f"ERROR: Could not find data files: {e}")
		return
	
	# Sort by index for consistency
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)
	
	print(f"\nProblem size:")
	print(f"  Candidates: {len(gras)}")
	print(f"  Positions:  {len(dorms)}")
	print(f"  Weight parameter (lambda): {weight}")
	
	# Convert to 0-based indexing
	dorms['house_id'] = dorms['house_id'] - 1
	dorms.iloc[:,4:] = dorms.iloc[:,4:] - 1
	gras['idx'] = gras['idx'] - 1
	
	bigN = 999999
	
	# Build preference matrices
	# p[i,j] = house j's ranking of candidate i (1=best, higher=worse)
	p = []
	for j_, j in dorms.iterrows():
		pj = []
		for i_, i in gras.iterrows():
			try:
				rank = j.iloc[4:].to_list().index(i.idx) + 1
				pj.append(rank)
			except ValueError:
				pj.append(bigN)  # House didn't rank this candidate
		p.append(pj)
	p = np.array(p).T  # Shape: (num_candidates, num_positions)
	
	# Only consider first 5 preferences (ranks 1-5), reject rank 6+
	p[p >= 6] = bigN
	
	# q[i,j] = candidate i's ranking of house j (1=best, 4=worst acceptable)
	q = []
	for i_, i in gras.iterrows():
		qi = []
		for j_, j in dorms.iterrows():
			rank = i.iloc[2:].to_list()[j.house_id]
			qi.append(rank)
		q.append(qi)
	q = np.array(q)  # Shape: (num_candidates, num_positions)
	
	# w[j] = tier weight for position j (higher tier = higher priority)
	w = np.array(dorms.tier.to_list())
	
	# Create the optimization model
	model = pulp.LpProblem("Housing_Assignment", pulp.LpMaximize)
	
	# Decision variables: x[i,j] = 1 if candidate i assigned to position j
	num_candidates = len(gras)
	num_positions = len(dorms)
	
	x = pulp.LpVariable.dicts("assign",
	                          ((i, j) for i in range(num_candidates) 
	                           for j in range(num_positions)),
	                          cat='Binary')
	
	# Objective function
	# Maximize: Σ (1/q[i,j])^w[j] + λ(1+1/p[i,j])^w[j]
	objective_terms = []
	
	for i in range(num_candidates):
		for j in range(num_positions):
			if q[i, j] < bigN and p[i, j] < bigN:
				# Candidate preference term: (1/q[i,j])^w[j]
				if q[i, j] > 0:
					cand_score = (1.0 / q[i, j]) ** w[j]
				else:
					cand_score = 0
				
				# House preference term: (1+1/p[i,j])^w[j]
				if p[i, j] > 0:
					house_score = (1.0 + 1.0 / p[i, j]) ** w[j]
				else:
					house_score = 0
				
				# Combined score
				total_score = cand_score + weight * house_score
				
				if total_score > 0:
					objective_terms.append(total_score * x[(i, j)])
	
	model += pulp.lpSum(objective_terms), "Total_Preference_Score"
	
	# Constraints
	# 1. Each position gets at most one candidate
	for j in range(num_positions):
		model += (
			pulp.lpSum(x[(i, j)] for i in range(num_candidates)) <= 1,
			f"Position_{j}_capacity"
		)
	
	# 2. Each candidate gets at most one position
	for i in range(num_candidates):
		model += (
			pulp.lpSum(x[(i, j)] for j in range(num_positions)) <= 1,
			f"Candidate_{i}_assignment"
		)
	
	# 3. Reject candidate rankings 3+ (only accept 1-2)
	# 1 = Can see myself as GRA supporting this community
	# 2 = Can see myself as GRA supporting with reservations
	# 3 = Cannot see myself as GRA supporting
	# 4 = Did not interview
	for i in range(num_candidates):
		for j in range(num_positions):
			if q[i, j] >= 3:
				model += x[(i, j)] == 0, f"Candidate_{i}_rejects_position_{j}"
	
	# 4. Reject if house didn't rank candidate (or ranked 6+)
	for i in range(num_candidates):
		for j in range(num_positions):
			if p[i, j] >= bigN:
				model += x[(i, j)] == 0, f"House_{j}_didnt_rank_candidate_{i}"
	
	# Solve
	print("\nSolving...")
	
	# Use CBC solver (free, open-source, included with PuLP)
	solver = pulp.PULP_CBC_CMD(msg=False)
	model.solve(solver)
	
	# Process results
	status = pulp.LpStatus[model.status]
	
	if status == 'Optimal':
		print("✓ Optimal solution found!")
		print(f"  Objective value: {pulp.value(model.objective):.4f}")
		
		# Extract solution
		assignments = []
		for i in range(num_candidates):
			for j in range(num_positions):
				if pulp.value(x[(i, j)]) > 0.5:  # Binary variable check
					dorm = dorms.iloc[j]['house']
					tier = dorms.iloc[j]['tier']
					candidate = gras.iloc[i]['Name']
					rank_dc = int(p[i, j]) if p[i, j] < bigN else 'Unranked'
					rank_cd = int(q[i, j]) if q[i, j] < bigN else 'Unranked'
					assignments.append([dorm, candidate, tier, rank_dc, rank_cd])
		
		# Create results dataframe
		df = pd.DataFrame(assignments, 
		                  columns=['House', 'Candidate', 'Tier', 
		                          'Rank House-Candidate', 'Rank Candidate-House'])
		df = df.sort_values(by='House', ascending=True)
		
		# Print summary
		print("\n" + "=" * 70)
		print("ASSIGNMENT RESULTS")
		print("=" * 70)
		print(df.to_string(index=False))
		print("=" * 70)
		
		# Statistics
		print(f"\nStatistics:")
		print(f"  Total assignments: {len(df)}")
		print(f"  Candidates placed: {len(df)} / {num_candidates} ({100*len(df)/num_candidates:.1f}%)")
		print(f"  Positions filled: {len(df)} / {num_positions} ({100*len(df)/num_positions:.1f}%)")
		
		# Preference statistics
		if len(df) > 0:
			valid_cd_ranks = df[df['Rank Candidate-House'] != 'Unranked']['Rank Candidate-House']
			valid_dc_ranks = df[df['Rank House-Candidate'] != 'Unranked']['Rank House-Candidate']
			
			if len(valid_cd_ranks) > 0:
				print(f"\n  Candidate satisfaction:")
				print(f"    Average rank: {valid_cd_ranks.mean():.2f}")
				print(f"    Got 1st choice: {(valid_cd_ranks == 1).sum()} ({100*(valid_cd_ranks == 1).sum()/len(valid_cd_ranks):.1f}%)")
				print(f"    Got top 2: {(valid_cd_ranks <= 2).sum()} ({100*(valid_cd_ranks <= 2).sum()/len(valid_cd_ranks):.1f}%)")
			
			if len(valid_dc_ranks) > 0:
				print(f"\n  House satisfaction:")
				print(f"    Average rank: {valid_dc_ranks.mean():.2f}")
				print(f"    Got 1st choice: {(valid_dc_ranks == 1).sum()} ({100*(valid_dc_ranks == 1).sum()/len(valid_dc_ranks):.1f}%)")
				print(f"    Got top 2: {(valid_dc_ranks <= 2).sum()} ({100*(valid_dc_ranks <= 2).sum()/len(valid_dc_ranks):.1f}%)")
		
		# Save results
		df.to_csv(output, index=False)
		print(f"\nResults saved to: {output}")
		
	elif status == 'Infeasible':
		print("\n✗ ERROR: Problem is infeasible!")
		print("  This means no valid assignment exists given the constraints.")
		print("  Possible causes:")
		print("  - Too many candidates with limited house preferences")
		print("  - Too many houses with limited candidate rankings")
		print("  - Conflicting constraints")
	else:
		print(f"\n✗ Solver ended with status: {status}")
	
	print("\n" + "=" * 70)


if __name__ == '__main__':
	import argparse
	
	parser = argparse.ArgumentParser(
		description='Solve housing staff assignment problem using PuLP')
	parser.add_argument('--weight', type=float, default=1.0,
	                    help='Weight for house preferences (default: 1.0). '
	                         'Larger values favor house->candidate preferences.')
	parser.add_argument('--data-dir', type=str, default='data',
	                    help='Directory containing a_house_pref.csv and '
	                         'a_candidate_pref.csv (default: data). '
	                         'Use this to switch between rounds, e.g. '
	                         'data/2026/round2.')
	parser.add_argument('--house-file', type=str, default=None,
	                    help='Explicit path to house preferences CSV '
	                         '(overrides --data-dir).')
	parser.add_argument('--candidate-file', type=str, default=None,
	                    help='Explicit path to candidate preferences CSV '
	                         '(overrides --data-dir).')
	parser.add_argument('--output', type=str, default='result_pulp.csv',
	                    help='Output CSV path (default: result_pulp.csv).')
	
	args = parser.parse_args()
	main(weight=args.weight,
	     data_dir=args.data_dir,
	     output=args.output,
	     house_file=args.house_file,
	     candidate_file=args.candidate_file)
