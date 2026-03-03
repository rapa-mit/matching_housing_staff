#!/usr/bin/env python3
from gurobipy import *
import pandas as pd
import numpy as np

def main():
	# Read data
	dorms = pd.read_csv('data/2024/a_house_pref.csv')
	gras = pd.read_csv('data/2024/a_candidate_pref.csv')
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)

	# A larger value will give preference to house--> candidate
	#  preference, while a smaller value will give preference
	#  to candidate --> house preference
	# Fixed: was 1e-7 which essentially ignored house preferences
	weight = 1.0

	# Convert to 0-based indexing consistently
	dorms['house_id'] = dorms['house_id'] - 1
	dorms.iloc[:,4:] = dorms.iloc[:,4:] - 1
	gras['idx'] = gras['idx'] - 1

	bigN = 999999
	# Formatting matrices - p[i,j] = house j's ranking of candidate i
	p = []
	for j_, j in dorms.iterrows():
	    pj = []
	    for i_, i in gras.iterrows():    
	        try:
	            a = j.iloc[4:].to_list().index(i.idx)+1
	            pj.append(a)
	        except:
	            pj.append(bigN)
	    p.append(pj)
	p = np.array(p)
	p = np.matrix(p).T

	# Only consider first 5 preferences (ranks 1-5), reject rank 6+
	p[p >= 6] = bigN


	# q[i,j] = candidate i's ranking of house j (1=top choice, 4=lowest acceptable)
	q = []
	for i_, i in gras.iterrows():
	    qi = []
	    for j_, j in dorms.iterrows():
	        a = i.iloc[2:].to_list()[j.house_id]
	        qi.append(a)
	    q.append(qi)
	q = np.matrix(q)

	#print(q[42,:])
	#pause


	w = np.array(dorms.tier.to_list())

	# Building Model
	# i = gras
	# j = dorms
	model = Model('Assignment')
	model.setParam('OutputFlag', False)  # suppress generic printouts
	model.setObjective(0, GRB.MAXIMIZE) 

	# Variables
	rows, cols = p.shape
	rows = range(rows)
	cols = range(cols)

	x = model.addVars(rows, cols, vtype = GRB.BINARY, name='x') 


	# Objective: Maximize weighted preferences (avoid division by bigN)
	# Only include terms where both candidate and house have valid preferences
	obj = sum(
		(((1/q[i,j])**w[j]) if q[i,j] < bigN else 0) * x[i,j] + 
		(weight * ((1+1/p[i,j])**w[j]) if p[i,j] < bigN else 0) * x[i,j]
		for i in rows for j in cols
	)
	model.setObjective(obj)

	# Constraints
	# At most one candidate per position (allow unfilled positions)
	model.addConstrs((sum(x[i, j] for i in rows) <= 1 for j in cols), name='position_constr')

	# At most one position per candidate
	model.addConstrs((sum(x[i, j] for j in cols) <= 1 for i in rows), name='candidate_constr')

	# Reject candidates ranked 5+ (only accept ranks 1-4 where 1=best)
	model.addConstrs((x[i, j] == 0 for i in rows for j in cols if q[i,j] >= 5), name='candidate_rank_filter')

	# If dorms did not rank candidate (rank >= 6 after filtering), reject assignment
	model.addConstrs((x[i, j] == 0 for i in rows for j in cols if p[i,j] >= bigN), name='house_rank_filter')

	model.update()                        
	model.optimize()

	# Check solution status
	if model.status == GRB.OPTIMAL:
		print(f"Optimal solution found! Objective value: {model.objVal:.2f}")
	elif model.status == GRB.INFEASIBLE:
		print("ERROR: Problem is infeasible. Check constraints and data.")
		model.computeIIS()
		print("Constraints in IIS:")
		for c in model.getConstrs():
			if c.IISConstr:
				print(f"  {c.constrName}")
		return
	else:
		print(f"Optimization ended with status {model.status}")
		return

	solution = model.getAttr('x', x)
	solution2 = {k:v for k,v in solution.items() if v > 0.5}  # Use > 0.5 for binary variables
	print('\n\n-------------- Assignments ---------------------')
	lis = []
	for pair, v in solution2.items():
		i,j = pair
		# Convert back to 1-indexed for display
		dorm = dorms.loc[dorms.idx==j,'house'].tolist()[0]
		tier = dorms.loc[dorms.idx==j,'tier'].tolist()[0]
		candidate = gras.loc[gras.idx==i, 'Name'].tolist()[0]
		# Get house ranking of candidate
		rank_dc = int(p[i,j]) if p[i,j] < bigN else 'Unranked'
		# Get candidate ranking of house
		rank_cd = int(q[i,j]) if q[i,j] < bigN else 'Unranked'
		lis.append([dorm, candidate, tier, rank_dc, rank_cd])
	df = (pd.DataFrame(lis, columns=['House', 'Candidate', 'Tier', 'Rank House-Candidate', 'Rank Candidate-House']))
	print(df.sort_values(by='House', ascending=True))
	print('----------------------------------------------------')
	print(f'\nTotal assignments: {len(df)}')
	print(f'Candidates placed: {len(df)} / {len(gras)}')
	print(f'Positions filled: {len(df)} / {len(dorms)}')
	print('\n')
	df.to_csv('result.csv', index=False)

# Run the main function
if __name__ == '__main__':
	main()