#!/bin/bash
app="matching-housing-app"
docker build -t ${app} .
docker run -p 8080:8000 -t -i --env=GRB_CLIENT_LOG=3 --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro ${app}

#docker run -p 8080:8000 -t -i  --env=GRB_CLIENT_LOG=3 --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro my-gurobi-app
#  	--name=${app} \
#  	-v $PWD:/app ${app}

#docker run -p 8080:8000 -t -i  --env=GRB_CLIENT_LOG=3 --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro my-gurobi-app
