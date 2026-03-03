#!/usr/bin/env python3
"""
Compare results from different optimization solvers
"""

import pandas as pd
import sys


def compare_results():
	"""Compare results from Gurobi, OR-Tools, and PuLP implementations."""
	
	print("=" * 80)
	print("SOLVER COMPARISON")
	print("=" * 80)
	
	# Load results
	results = {}
	files = {
		'Gurobi': 'result.csv',
		'OR-Tools': 'result_ortools.csv',
		'PuLP': 'result_pulp.csv'
	}
	
	for name, fname in files.items():
		try:
			df = pd.read_csv(fname)
			results[name] = df
			print(f"\n✓ Loaded {name} results: {len(df)} assignments")
		except FileNotFoundError:
			print(f"\n✗ {name} results not found ({fname})")
	
	if len(results) < 2:
		print("\nNeed at least 2 result files to compare.")
		return
	
	# Compare assignments
	print("\n" + "=" * 80)
	print("ASSIGNMENT COMPARISON")
	print("=" * 80)
	
	for name, df in results.items():
		print(f"\n{name}:")
		print(f"  Total assignments: {len(df)}")
		
		if len(df) > 0:
			# Get valid ranks (excluding 'Unranked')
			cd_ranks = df[df['Rank Candidate-House'] != 'Unranked']['Rank Candidate-House']
			dc_ranks = df[df['Rank House-Candidate'] != 'Unranked']['Rank House-Candidate']
			
			if len(cd_ranks) > 0:
				print(f"  Candidate avg rank: {cd_ranks.mean():.2f}")
				print(f"    1st choice: {(cd_ranks == 1).sum()} ({100*(cd_ranks == 1).sum()/len(cd_ranks):.1f}%)")
			
			if len(dc_ranks) > 0:
				print(f"  House avg rank: {dc_ranks.mean():.2f}")
				print(f"    1st choice: {(dc_ranks == 1).sum()} ({100*(dc_ranks == 1).sum()/len(dc_ranks):.1f}%)")
	
	# Check for differences
	if len(results) >= 2:
		print("\n" + "=" * 80)
		print("DIFFERENCES")
		print("=" * 80)
		
		solvers = list(results.keys())
		for i in range(len(solvers)):
			for j in range(i+1, len(solvers)):
				name1, name2 = solvers[i], solvers[j]
				df1, df2 = results[name1], results[name2]
				
				# Create sets of (candidate, house) pairs
				pairs1 = set(zip(df1['Candidate'], df1['House']))
				pairs2 = set(zip(df2['Candidate'], df2['House']))
				
				only_in_1 = pairs1 - pairs2
				only_in_2 = pairs2 - pairs1
				common = pairs1 & pairs2
				
				print(f"\n{name1} vs {name2}:")
				print(f"  Same assignments: {len(common)}")
				print(f"  Different: {len(only_in_1) + len(only_in_2)}")
				
				if only_in_1:
					print(f"  Only in {name1}:")
					for cand, house in sorted(only_in_1)[:5]:  # Show first 5
						print(f"    {cand} -> {house}")
					if len(only_in_1) > 5:
						print(f"    ... and {len(only_in_1) - 5} more")
				
				if only_in_2:
					print(f"  Only in {name2}:")
					for cand, house in sorted(only_in_2)[:5]:  # Show first 5
						print(f"    {cand} -> {house}")
					if len(only_in_2) > 5:
						print(f"    ... and {len(only_in_2) - 5} more")
	
	print("\n" + "=" * 80)


if __name__ == '__main__':
	compare_results()
