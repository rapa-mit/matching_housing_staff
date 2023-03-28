#!/bin/bash
docker run -p 8080:8000 -v `pwd`/app:/app -t -i gra-dorm-matching:0.0 /bin/bash -c "cd /app; ./start_script.sh"
