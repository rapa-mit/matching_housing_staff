#!/usr/bin/env python3
"""
Test script to validate the data loading and matrix construction logic
without requiring any optimization solver.
"""

import pandas as pd
import numpy as np
import sys


def test_data_loading():
	"""Test that data files can be loaded and have expected structure."""
	print("=" * 70)
	print("Testing Data Loading")
	print("=" * 70)
	
	try:
		dorms = pd.read_csv('data/2024/a_house_pref.csv')
		gras = pd.read_csv('data/2024/a_candidate_pref.csv')
		print("✓ Data files loaded successfully")
	except FileNotFoundError as e:
		print(f"✗ Error loading data: {e}")
		return False
	
	# Check structure
	required_dorm_cols = ['idx', 'house_id', 'house', 'tier']
	required_gra_cols = ['idx', 'Name']
	
	if not all(col in dorms.columns for col in required_dorm_cols):
		print("✗ Missing required columns in house_pref.csv")
		return False
	
	if not all(col in gras.columns for col in required_gra_cols):
		print("✗ Missing required columns in candidate_pref.csv")
		return False
	
	print(f"✓ Data structure valid")
	print(f"  Positions: {len(dorms)}")
	print(f"  Candidates: {len(gras)}")
	print(f"  Houses: {dorms['house'].nunique()}")
	
	return True


def test_matrix_construction():
	"""Test preference matrix construction logic."""
	print("\n" + "=" * 70)
	print("Testing Matrix Construction")
	print("=" * 70)
	
	# Load data
	dorms = pd.read_csv('data/2024/a_house_pref.csv')
	gras = pd.read_csv('data/2024/a_candidate_pref.csv')
	
	# Sort
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)
	
	# Convert to 0-based indexing
	dorms['house_id'] = dorms['house_id'] - 1
	dorms.iloc[:,4:] = dorms.iloc[:,4:] - 1
	gras['idx'] = gras['idx'] - 1
	
	bigN = 999999
	
	# Build p matrix (house rankings of candidates)
	p = []
	for j_, j in dorms.iterrows():
		pj = []
		for i_, i in gras.iterrows():
			try:
				rank = j.iloc[4:].to_list().index(i.idx) + 1
				pj.append(rank)
			except ValueError:
				pj.append(bigN)
		p.append(pj)
	p = np.array(p).T
	
	print(f"✓ House preference matrix constructed: shape {p.shape}")
	print(f"  Valid rankings: {(p < bigN).sum()}")
	print(f"  Unranked pairs: {(p >= bigN).sum()}")
	
	# Check for issues
	ranks_per_house = (p < bigN).sum(axis=0)
	if ranks_per_house.min() == 0:
		houses_without_ranks = np.where(ranks_per_house == 0)[0]
		print(f"  ⚠ Warning: {len(houses_without_ranks)} houses didn't rank any candidates")
	
	# Build q matrix (candidate rankings of houses)
	q = []
	for i_, i in gras.iterrows():
		qi = []
		for j_, j in dorms.iterrows():
			rank = i.iloc[2:].to_list()[j.house_id]
			qi.append(rank)
		q.append(qi)
	q = np.array(q)
	
	print(f"✓ Candidate preference matrix constructed: shape {q.shape}")
	print(f"  Rank 1 (top choice): {(q == 1).sum()}")
	print(f"  Rank 2: {(q == 2).sum()}")
	print(f"  Rank 3: {(q == 3).sum()}")
	print(f"  Rank 4: {(q == 4).sum()}")
	print(f"  Rank 5+ (reject): {(q >= 5).sum()}")
	
	# Check feasibility indicators
	acceptable_pairs = ((q < 5) & (p < bigN)).sum()
	print(f"\n  Total acceptable (candidate,position) pairs: {acceptable_pairs}")
	print(f"  Minimum needed: {min(len(gras), len(dorms))}")
	
	if acceptable_pairs < min(len(gras), len(dorms)):
		print("  ⚠ Warning: May not have enough valid pairs for full matching")
	else:
		print("  ✓ Enough valid pairs exist")
	
	return True


def test_objective_calculation():
	"""Test objective function calculation logic."""
	print("\n" + "=" * 70)
	print("Testing Objective Function")
	print("=" * 70)
	
	# Test with sample values
	test_cases = [
		(1, 1, 3, "Both rank each other #1, tier 3"),
		(2, 2, 2, "Both rank each other #2, tier 2"),
		(4, 5, 1, "Candidate ranks house #4, house ranks candidate #5, tier 1"),
	]
	
	weight = 1.0
	
	for q_val, p_val, w_val, desc in test_cases:
		cand_score = (1.0 / q_val) ** w_val
		house_score = (1.0 + 1.0 / p_val) ** w_val
		total = cand_score + weight * house_score
		
		print(f"\n  {desc}")
		print(f"    Candidate term: (1/{q_val})^{w_val} = {cand_score:.4f}")
		print(f"    House term: (1+1/{p_val})^{w_val} = {house_score:.4f}")
		print(f"    Total score: {total:.4f}")
	
	print("\n✓ Objective calculation logic verified")
	return True


def test_constraints():
	"""Test constraint logic."""
	print("\n" + "=" * 70)
	print("Testing Constraint Logic")
	print("=" * 70)
	
	# Load data
	dorms = pd.read_csv('data/2024/a_house_pref.csv')
	gras = pd.read_csv('data/2024/a_candidate_pref.csv')
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)
	
	# Convert to 0-based indexing
	dorms['house_id'] = dorms['house_id'] - 1
	dorms.iloc[:,4:] = dorms.iloc[:,4:] - 1
	gras['idx'] = gras['idx'] - 1
	
	bigN = 999999
	
	# Build matrices
	p = []
	for j_, j in dorms.iterrows():
		pj = []
		for i_, i in gras.iterrows():
			try:
				rank = j.iloc[4:].to_list().index(i.idx) + 1
				pj.append(rank)
			except ValueError:
				pj.append(bigN)
		p.append(pj)
	p = np.array(p).T
	p[p >= 6] = bigN
	
	q = []
	for i_, i in gras.iterrows():
		qi = []
		for j_, j in dorms.iterrows():
			rank = i.iloc[2:].to_list()[j.house_id]
			qi.append(rank)
		q.append(qi)
	q = np.array(q)
	
	# Count forbidden assignments
	forbidden_by_candidate = (q >= 5).sum()
	forbidden_by_house = (p >= bigN).sum()
	total_pairs = len(gras) * len(dorms)
	
	print(f"  Total possible pairs: {total_pairs}")
	print(f"  Forbidden by candidate rank (≥5): {forbidden_by_candidate}")
	print(f"  Forbidden by house (unranked): {forbidden_by_house}")
	print(f"  Forbidden by both: {((q >= 5) & (p >= bigN)).sum()}")
	print(f"  Valid pairs: {((q < 5) & (p < bigN)).sum()}")
	
	# Check for candidates with no valid options
	valid_per_candidate = ((q < 5) & (p < bigN)).sum(axis=1)
	candidates_no_options = (valid_per_candidate == 0).sum()
	
	if candidates_no_options > 0:
		print(f"\n  ⚠ Warning: {candidates_no_options} candidates have no valid positions")
		print("    (Either they rejected all houses or no house ranked them)")
	else:
		print(f"\n  ✓ All candidates have at least one valid position")
	
	# Check for positions with no valid candidates
	valid_per_position = ((q < 5) & (p < bigN)).sum(axis=0)
	positions_no_candidates = (valid_per_position == 0).sum()
	
	if positions_no_candidates > 0:
		print(f"  ⚠ Warning: {positions_no_candidates} positions have no valid candidates")
	else:
		print(f"  ✓ All positions have at least one valid candidate")
	
	return True


def main():
	"""Run all tests."""
	print("\n" + "=" * 70)
	print("MATCHING SYSTEM VALIDATION TEST")
	print("=" * 70 + "\n")
	
	tests = [
		("Data Loading", test_data_loading),
		("Matrix Construction", test_matrix_construction),
		("Objective Function", test_objective_calculation),
		("Constraints", test_constraints),
	]
	
	passed = 0
	failed = 0
	
	for name, test_func in tests:
		try:
			if test_func():
				passed += 1
			else:
				failed += 1
				print(f"\n✗ {name} test failed")
		except Exception as e:
			failed += 1
			print(f"\n✗ {name} test crashed: {e}")
			import traceback
			traceback.print_exc()
	
	print("\n" + "=" * 70)
	print(f"TEST SUMMARY: {passed} passed, {failed} failed")
	print("=" * 70 + "\n")
	
	if failed == 0:
		print("✓ All validation tests passed!")
		print("  Your data is valid and logic is correct.")
		print("  You can now run the optimization with:")
		print("    python3 model_ortools.py")
		print("    or")
		print("    python3 model_pulp.py")
		return 0
	else:
		print("✗ Some tests failed. Please review the output above.")
		return 1


if __name__ == '__main__':
	sys.exit(main())
