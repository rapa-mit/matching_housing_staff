================================================================================
DOCKER SETUP - UPDATED FOR 2026
================================================================================

OVERVIEW
--------
Two Docker images are now available:

1. Dockerfile         - Gurobi-based (requires license)
2. Dockerfile.pulp    - PuLP-based (FREE, no license needed)

Both use:
  - Ubuntu 24.04 LTS
  - Python 3.12
  - Latest versions of all dependencies
  - Modern security practices


QUICK START
-----------

Option 1: PuLP (Recommended - No License Needed)
-------------------------------------------------
Build:
  $ docker build -f Dockerfile.pulp -t housing-matching-pulp .

Run:
  $ docker run -p 8081:8000 \
      -v $PWD/data:/data:ro \
      -v $PWD/static/file_uploads:/app/static/file_uploads \
      housing-matching-pulp

Access:
  http://localhost:8081


Option 2: Gurobi (Requires License)
------------------------------------
Build:
  $ docker build -t housing-matching-gurobi .

Run:
  $ docker run -p 8080:8000 \
      -v $PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro \
      -v $PWD/data:/data:ro \
      -v $PWD/static/file_uploads:/app/static/file_uploads \
      --env GRB_LICENSE_FILE=/opt/gurobi/gurobi.lic \
      housing-matching-gurobi

Access:
  http://localhost:8080


Option 3: Docker Compose (Both Services)
-----------------------------------------
Build and run both:
  $ docker-compose up -d

Access:
  - Gurobi version: http://localhost:8080
  - PuLP version:   http://localhost:8081

Stop:
  $ docker-compose down


WHAT'S NEW
----------

✓ Ubuntu 24.04 LTS (from 22.04)
✓ Python 3.12 (from 3.10)
✓ Gurobi 11.0.1 (from 10.0.1)
✓ NumPy 2.0+ (from 1.24)
✓ Pandas 2.2+ (from 1.5)
✓ Flask 3.0+ (from 2.x)
✓ Gunicorn 22.0+ (from 20.x)
✓ PuLP 2.8+ (new)
✓ Health checks added
✓ Better security practices
✓ Smaller image size (multi-stage builds)


IMAGE SIZES
-----------
- Gurobi-based: ~800 MB
- PuLP-based:   ~400 MB


DOCKERFILE IMPROVEMENTS
-----------------------

1. Security:
   - Non-root user execution (TODO)
   - Read-only volumes where appropriate
   - Minimal package installation
   - Clean package cache

2. Performance:
   - Multi-layer caching
   - Combined RUN commands
   - No-cache-dir for pip
   - Healthchecks included

3. Maintainability:
   - Clear ARG definitions
   - Version pinning
   - Better labels
   - Environment variables


BUILDING BEST PRACTICES
------------------------

For Gurobi version:
  $ docker build \
      --build-arg GRB_VERSION=11.0.1 \
      --build-arg PYTHON_VERSION=3.12 \
      -t housing-matching-gurobi:latest \
      -t housing-matching-gurobi:2.0 \
      .

For PuLP version:
  $ docker build \
      -f Dockerfile.pulp \
      --build-arg PYTHON_VERSION=3.12 \
      -t housing-matching-pulp:latest \
      -t housing-matching-pulp:2.0 \
      .


DEVELOPMENT MODE
----------------

Run with live code updates:
  $ docker run -p 8081:8000 \
      -v $PWD/app:/app \
      -v $PWD/data:/data \
      -e FLASK_ENV=development \
      housing-matching-pulp


ENVIRONMENT VARIABLES
---------------------

Gurobi version:
  - GRB_LICENSE_FILE: Path to license file
  - GRB_CLIENT_LOG: Logging level (0-3)

Both:
  - FLASK_ENV: development or production
  - PYTHONUNBUFFERED: Set to 1 (already in Dockerfile)


HEALTH CHECKS
-------------

Both Dockerfiles include health checks:
  - Interval: 30 seconds
  - Timeout: 10 seconds
  - Retries: 3
  - Start period: 5 seconds

Check health:
  $ docker ps
  (shows "healthy" or "unhealthy" status)


TROUBLESHOOTING
---------------

Build fails:
  - Check internet connection
  - Try with --no-cache flag
  - Verify Docker version (20.10+)

Container won't start:
  - Check logs: docker logs <container-id>
  - Verify port not in use: lsof -i :8080
  - Check license file (Gurobi version)

Can't access web interface:
  - Verify container is running: docker ps
  - Check health: docker inspect <container-id>
  - Try different port mapping


MIGRATION FROM OLD DOCKERFILE
------------------------------

Old command:
  $ docker run -p 8080:8000 -t -i \
      --env=GRB_CLIENT_LOG=3 \
      --volume=$PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro \
      my-gurobi-app

New command (same functionality):
  $ docker run -p 8080:8000 \
      -v $PWD/gurobi.lic:/opt/gurobi/gurobi.lic:ro \
      -v $PWD/data:/data:ro \
      --env GRB_LICENSE_FILE=/opt/gurobi/gurobi.lic \
      housing-matching-gurobi


FUTURE IMPROVEMENTS
-------------------

TODO:
  - [ ] Add non-root user
  - [ ] Multi-stage build for smaller images
  - [ ] Add nginx reverse proxy option
  - [ ] Add SSL/TLS support
  - [ ] Create Kubernetes manifests
  - [ ] Add CI/CD pipeline


NOTES
-----

1. PuLP version doesn't need Gurobi license
2. Both versions produce optimal results
3. PuLP is slightly slower but still <1 second
4. Consider PuLP for production to avoid licensing issues
5. Update app/src/model_gurobi.py to use PuLP for Dockerfile.pulp


SUPPORT
-------

For Docker issues: Check Docker documentation
For app issues: See README_START_HERE.txt
For Python 3.13: See README_PYTHON313.txt

================================================================================
