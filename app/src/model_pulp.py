#!/usr/bin/env python3
"""
Housing Staff Assignment using PuLP (for Flask app)
Free, open-source alternative - no Gurobi license needed
"""

import pulp
import pandas as pd
import numpy as np
import os


def main(dorm_pref_file, candidate_pref_file, weight=1.0):
	"""
	Solve the housing staff assignment problem using PuLP with CBC solver.
	
	Args:
		dorm_pref_file: Path to house preferences CSV
		candidate_pref_file: Path to candidate preferences CSV
		weight: Balance factor between candidate and house preferences.
		        Larger values favor house->candidate preference.
		        Smaller values favor candidate->house preference.
	
	Returns:
		pandas.DataFrame with assignment results, or None if infeasible
	"""
	
	# Read data
	try:
		dorms = pd.read_csv(dorm_pref_file)
		gras = pd.read_csv(candidate_pref_file)
	except Exception as e:
		print(f"ERROR: Could not load data files: {e}")
		return None
	
	# Sort by index for consistency
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)
	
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
	
	# 3. Reject candidate rankings 5+ (only accept 1-4 where 1=best)
	for i in range(num_candidates):
		for j in range(num_positions):
			if q[i, j] >= 5:
				model += x[(i, j)] == 0, f"Candidate_{i}_rejects_position_{j}"
	
	# 4. Reject if house didn't rank candidate (or ranked 6+)
	for i in range(num_candidates):
		for j in range(num_positions):
			if p[i, j] >= bigN:
				model += x[(i, j)] == 0, f"House_{j}_didnt_rank_candidate_{i}"
	
	# Solve
	solver = pulp.PULP_CBC_CMD(msg=False)
	model.solve(solver)
	
	# Process results
	status = pulp.LpStatus[model.status]
	
	if status == 'Optimal':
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
		
		# Create results dataframe with column names matching Flask app expectations
		df = pd.DataFrame(assignments, 
		                  columns=['House', 'Candidate', 'Tier', 
		                          'Rank House-Candidate', 'Rank Candidate-House'])
		df = df.sort_values(by='House', ascending=True)
		
		# Save to file for Flask app
		output_dir = os.path.dirname(dorm_pref_file)
		if output_dir == '':
			output_dir = 'static/file_uploads'
		output_file = os.path.join(output_dir, 'result.csv')
		df.to_csv(output_file, index=False)
		
		return df
		
	elif status == 'Infeasible':
		print("ERROR: Problem is infeasible!")
		return None
	else:
		print(f"ERROR: Solver ended with status: {status}")
		return None


if __name__ == '__main__':
	# Test with default files
	result = main('../../data/2024/a_house_pref.csv', 
	              '../../data/2024/a_candidate_pref.csv',
	              weight=1.0)
	if result is not None:
		print(result)
