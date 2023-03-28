# Dockerfile
# Parent image
FROM ubuntu:22.04

# Required installations
RUN apt-get -y update && apt-get install -y \
  python3 \
  python3-pip \
  make \
  unzip \
  mercurial \
  wget \
  libgmp3-dev \
  vim

RUN pip3 install --upgrade pip
RUN pip3 install Flask
RUN pip3 install flask-cors
RUN pip3 install psutil

RUN pip3 install numpy==1.24.2
RUN pip3 install scipy==1.10.1
RUN pip3 install tabulate==0.9.0
RUN pip3 install matplotlib==3.7.1

ADD app app


# CMD ["./start_script.sh"]
