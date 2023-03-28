# Assignment of Staff Candidates to Housing Positions

**To run the code do:** `python3 model_housing.py`

**To build image:** `docker build -t my-gurobi-app .`

**To run image:** `docker run -p 8080:8000 -t -i  --env=GRB_CLIENT_LOG=3 --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro my-gurobi-app`

**To access:** go to `http://127.0.0.1:8080/`

**Problem Formulation:**
Let $i$ be a staff candidate, let $j$ be a housing opening, and let $k$ be the house that opening $j$ belongs to. Then, let $x_{ij}$ be a variable equal to one if candidate $i$ is assigned to position $k$ at house $j$ and zero otherwise. To consider the preference that houses have over candidates, we incorporate a weight factor $p_{ij}$. Similarly, to account for the preferences that candidates have over dorms, we use the weight factor $q_{ij}$. To prioritize the assignment for different housing tiers (for example, a housing type tier III will have preference for assignment), we use a weight factor $w_j$. Finally, we let $\lambda$ be a parameter that trades off the importance of the candidate to house preference versus the house to candidate preference. The problem formulation we solve is the following:


$$ \max_{\mathbf{x}} \quad  \sum_i \sum_j (1/q_{ij})^{w_{j}} x_{ij} + \lambda(1+1/p_{ij})^{w_{j}}  x_{ij} $$

$$    \text{s.t.} \quad  \sum_i  x_{ij} <=1 \quad \forall j $$

$$     \sum_j \sum_k x_{ij} =1 \quad \forall i $$

$$     x_{ij} = 0 \quad \forall i, j \text{ if } q_{ij}>=3, $$

$$     x_{ij} \in \{0,1\} $$ 
