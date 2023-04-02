# Indicate the Gurobi reference image
FROM ubuntu:22.04

ARG GRB_VERSION=10.0.1
LABEL vendor="Gurobi"
LABEL version=${GRB_VERSION}

# Required installations
RUN apt-get -y update && apt-get install -y \
  python3 \
  python3-pip \
  make \
  unzip \
  mercurial \
  wget \
  libgmp3-dev 


RUN pip3 install --upgrade pip
RUN pip3 install Flask
RUN pip3 install flask-cors
RUN pip3 install psutil

RUN apt-get update \
    && apt-get install --no-install-recommends -y\
       ca-certificates  \
       p7zip-full \
       zip \
    && update-ca-certificates \
    && python3 -m pip install gurobipy==${GRB_VERSION} \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install numpy==1.24.2
RUN pip3 install pandas==1.5.3
#RUN pip3 install gurobipy==${GRB_VERSION}
RUN pip3 install Flask gunicorn
RUN pip3 install flask_httpauth

RUN rm -rf /var/lib/apt/lists/*

ADD app.py app.py
ADD wsgi.py wsgi.py
ADD gunicorn_config.py gunicorn_config.py
ADD gurobi.lic gurobi.lic
ADD src src
ADD static static
ADD templates templates
# ADD models models
# ADD run_local.sh run_local.sh
# ADD model_gurobi.py model_gurobi.py

#WORKDIR /app
#CMD ["sh", "start_script.sh"]
