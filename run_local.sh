#!/bin/bash
docker run -p 8080:8000 -t -i  --env=GRB_CLIENT_LOG=3 --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro my-gurobi-app
