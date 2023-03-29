from gurobipy import *
import pandas as pd
import numpy as np

def main(lambd=1):
	# Read data
	dorms = pd.read_csv('static/file_uploads/house_pref.csv')
	gras = pd.read_csv('static/file_uploads/candidate_pref.csv')
	gras = gras.sort_values(by='idx', ascending=True)
	dorms = dorms.sort_values(by='idx', ascending=True)

	# A largeer value will give preference to house--> candidate
	#  preference, while a smaller value will give preference
	#  to candidate --> house preference
	weight = lambd

	dorms.house_id = dorms.house_id - 1
	dorms.iloc[:,4:] = dorms.iloc[:,4:] - 1
	gras.idx = gras.idx - 1

	bigN = 999999
	# Formatting matrices 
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

	# replace so that it is only considered the first 4 preferences
	p[p >= 5] = bigN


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


	# Objective
	obj = sum(((1/q[i,j])*w[j] * x[i,j])  + (weight*(1/p[i,j])*w[j] * x[i,j]) for i in rows for j in cols)
	model.setObjective(obj)

	# Constraints
	# one candidate per position
	model.addConstrs((sum(x[i, j] for i in rows) == 1 for j in cols), name='row_constr')

	# one position per candidate
	model.addConstrs((sum(x[i, j] for j in cols) <= 1 for i in rows), name='column_constr')

	# no rank 3 or 4 is allowed
	model.addConstrs((x[i, j] == 0 for i in rows for j in cols if q[i,j] >= 3), name='rank_3')

	# if dorms did not rank candidate then is not allowed
	model.addConstrs((x[i, j] == 0 for i in rows for j in cols if i not in dorms.iloc[j, 4:].to_list()))

	model.update()                        
	model.optimize()

	solution = model.getAttr('x', x)
	solution2 = {k:v for k,v in solution.items() if v==1}
	#print('\n\n-------------- Assignments ---------------------')
	lis = []
	for pair, v in solution2.items():
		i,j = pair
		dorm = dorms.loc[dorms.idx==j+1,'house'].tolist()[0]
		tier = dorms.loc[dorms.idx==j+1,'tier'].tolist()[0]
		candidate = gras.loc[gras.idx ==i, 'Name'].tolist()[0]
		try:
			rank_dc = dorms.loc[dorms.idx==j+1].values[0].tolist()[4:].index(i) + 1
		except:
			rank_dc = 'None'
		rank_cd = q[i,j]
		lis.append([dorm, candidate, tier, rank_dc, rank_cd])
	df = (pd.DataFrame(lis, columns=['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']))
	#print(df.sort_values(by='House', ascending=True))
	#print('----------------------------------------------------')
	#print('\n\n')
	df.to_csv('static/file_uploads/result.csv')

if __name__ == "__main__":
   main()
