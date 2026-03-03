#!/usr/bin/env python3
"""
Housing Staff Assignment using Google OR-Tools
Free, open-source alternative to Gurobi

To install: pip install ortools
"""

from ortools.sat.python import cp_model
import pandas as pd
import numpy as np


def main(weight=1.0):
	"""
	Solve the housing staff assignment problem using OR-Tools CP-SAT solver.
	
	Args:
		weight: Balance factor between candidate and house preferences.
		        Larger values favor house->candidate preference.
		        Smaller values favor candidate->house preference.
	"""
	print("=" * 70)
	print("Housing Staff Assignment Problem - OR-Tools Implementation")
	print("=" * 70)
	
	# Read data
	try:
		dorms = pd.read_csv('data/2024/a_house_pref.csv')
		gras = pd.read_csv('data/2024/a_candidate_pref.csv')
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
	
	# Create the CP-SAT model
	model = cp_model.CpModel()
	
	# Decision variables: x[i,j] = 1 if candidate i assigned to position j
	num_candidates = len(gras)
	num_positions = len(dorms)
	x = {}
	for i in range(num_candidates):
		for j in range(num_positions):
			x[i, j] = model.NewBoolVar(f'x_{i}_{j}')
	
	# Constraints
	# 1. Each position gets at most one candidate
	for j in range(num_positions):
		model.Add(sum(x[i, j] for i in range(num_candidates)) <= 1)
	
	# 2. Each candidate gets at most one position
	for i in range(num_candidates):
		model.Add(sum(x[i, j] for j in range(num_positions)) <= 1)
	
	# 3. Reject candidate rankings 5+ (only accept 1-4 where 1=best)
	for i in range(num_candidates):
		for j in range(num_positions):
			if q[i, j] >= 5:
				model.Add(x[i, j] == 0)
	
	# 4. Reject if house didn't rank candidate (or ranked 6+)
	for i in range(num_candidates):
		for j in range(num_positions):
			if p[i, j] >= bigN:
				model.Add(x[i, j] == 0)
	
	# Objective function
	# We need to maximize, but OR-Tools uses integer coefficients
	# Scale the objective to avoid floating point issues
	# Original: max Σ (1/q[i,j])^w[j] + λ(1+1/p[i,j])^w[j]
	
	# Scale factor to convert to integers (use 10000 for good precision)
	scale = 10000
	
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
				
				# Scale to integer
				int_coeff = int(total_score * scale)
				
				if int_coeff > 0:
					objective_terms.append(int_coeff * x[i, j])
	
	# Maximize the objective
	model.Maximize(sum(objective_terms))
	
	# Solve
	print("\nSolving...")
	solver = cp_model.CpSolver()
	solver.parameters.log_search_progress = False
	solver.parameters.num_search_workers = 4  # Use parallel search
	
	status = solver.Solve(model)
	
	# Process results
	if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
		if status == cp_model.OPTIMAL:
			print("✓ Optimal solution found!")
		else:
			print("✓ Feasible solution found (may not be optimal)")
		
		print(f"  Objective value: {solver.ObjectiveValue() / scale:.4f}")
		print(f"  Solve time: {solver.WallTime():.3f} seconds")
		
		# Extract solution
		assignments = []
		for i in range(num_candidates):
			for j in range(num_positions):
				if solver.Value(x[i, j]) == 1:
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
		df.to_csv('result_ortools.csv', index=False)
		print(f"\nResults saved to: result_ortools.csv")
		
	elif status == cp_model.INFEASIBLE:
		print("\n✗ ERROR: Problem is infeasible!")
		print("  This means no valid assignment exists given the constraints.")
		print("  Possible causes:")
		print("  - Too many candidates with limited house preferences")
		print("  - Too many houses with limited candidate rankings")
		print("  - Conflicting constraints")
	else:
		print(f"\n✗ Solver ended with unexpected status: {status}")
	
	print("\n" + "=" * 70)


if __name__ == '__main__':
	import argparse
	
	parser = argparse.ArgumentParser(
		description='Solve housing staff assignment problem using OR-Tools')
	parser.add_argument('--weight', type=float, default=1.0,
	                    help='Weight for house preferences (default: 1.0). '
	                         'Larger values favor house->candidate preferences.')
	
	args = parser.parse_args()
	main(weight=args.weight)
