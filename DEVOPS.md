# DevOps Architecture: Docker, Kubernetes, and CI/CD

## Overview
This document explains the DevOps tools used in the Regional CSA Data Lake project and their roles in the data pipeline.

---

## 1. Docker — Containerization

### Role
Docker packages the Spark data processing pipeline and all dependencies into a portable, reproducible container.

### Components

#### `Dockerfile`
- **Builds** a container image with:
  - OpenJDK 11 (required for Spark/Hadoop)
  - Python 3.9
  - Apache Spark 3.3.0
  - PySpark and dependencies
- **Entry point:** `python scripts/ingest_to_bronze.py` (ingests raw telemetry to Bronze layer)

#### `requirements.txt`
- Specifies Python package versions (pyspark, py4j)
- Ensures consistent dependencies across all environments

### Benefits
- **Portability:** Runs on any machine with Docker (laptop, server, cloud)
- **Reproducibility:** Same code, same dependencies = same behavior everywhere
- **Isolation:** Pipeline doesn't interfere with host system libraries

### Usage
```bash
# Build the Docker image
docker build -t regional-csa-data-lake:latest .

# Run container for ingestion
docker run -v $(pwd)/data:/app/data regional-csa-data-lake:latest python scripts/ingest_to_bronze.py

# Run container for processing (Silver/Gold)
docker run -v $(pwd)/data:/app/data regional-csa-data-lake:latest python scripts/process_lake.py
```

---

## 2. Docker Compose — Local Development

### Role
Orchestrates multiple containers locally, simulating the production pipeline on your machine.

### Components (`docker-compose.yml`)
- **data-ingest:** Runs Bronze ingestion (depends on nothing)
- **data-process:** Runs Silver/Gold processing (depends on data-ingest)
- **csa-network:** Internal bridge network for container communication
- **Volumes:** Shared `/data` directory between containers and host

### Benefits
- **Multi-container orchestration:** Defines and runs the entire pipeline with one command
- **Dependency ordering:** data-process waits for data-ingest to finish
- **Port mapping:** Exposes Spark UI (port 4040) to localhost for monitoring

### Usage
```bash
# Run the entire pipeline locally
docker-compose up

# Run specific service
docker-compose up data-ingest

# View logs
docker-compose logs -f data-process
```

---

## 3. Kubernetes (K8s) — Orchestration & Scaling

### Role
Deploys and manages containerized workloads in production across a cluster of machines.

### Why Kubernetes?
- **Scalability:** Auto-scale pod replicas based on load
- **High availability:** Self-healing (restarts failed pods)
- **Resource management:** CPU/memory limits prevent one pod from consuming everything
- **Rolling updates:** Deploy new versions without downtime

### K8s Manifests

#### `k8s/configmap.yaml`
Stores environment variables (PySpark config) that pods read at runtime.
```yaml
csa-data-lake-config:
  PYSPARK_PYTHON: /usr/bin/python3
  PYSPARK_DRIVER_PYTHON: /usr/bin/python3
```

#### `k8s/deployment.yaml`
Defines two deployments:

1. **csa-data-ingest** — Runs Bronze ingestion
   - 1 replica
   - Mounts shared storage for `/data`
   - Resource requests: 500m CPU, 512 MB memory

2. **csa-data-process** — Runs Silver/Gold processing
   - 1 replica
   - Exposes Spark UI on port 4040
   - Resource requests: 1 CPU, 1 GB memory

#### `k8s/service.yaml`
Exposes the Spark UI (port 4040) to the outside world via NodePort, enabling remote monitoring.

### Benefits
- **Production-grade:** Handles crashes, scaling, rolling updates automatically
- **Resource efficiency:** Only allocates needed CPU/memory per pod
- **Persistent state:** Volumes preserve data across pod restarts

### Usage
```bash
# Deploy to Kubernetes cluster
kubectl apply -f k8s/

# Monitor deployments
kubectl get deployments
kubectl logs deployment/csa-data-ingest

# Access Spark UI (from inside cluster or via port-forward)
kubectl port-forward svc/csa-data-process-ui 4040:4040
# Then visit http://localhost:4040
```

---

## 4. GitHub Actions — CI/CD Pipeline

### Role
Automates testing, building, and deployment whenever you push code or open a PR.

### Workflow (`/.github/workflows/ci-cd.yml`)

#### **Test Job**
Runs on all pushes and PRs:
1. Check out code
2. Install Python 3.9 + dependencies
3. Compile Python scripts (syntax check)
4. Lint with flake8 (optional style checks)
5. Test imports (verify PySpark works)

**Triggers:** Any push to `main`, `develop`, or `feature/*`

#### **Docker Build Job**
Runs only on successful tests and pushes:
1. Build Docker image with tag `sha` (commit hash)
2. Verify image exists

**Triggers:** After test job passes

#### **Deploy Job**
Runs only on pushes to `main`:
1. Placeholder for Kubernetes deployment
2. Would run `kubectl apply -f k8s/` to deploy to cluster

**Triggers:** After docker-build succeeds AND on `main` branch

### Benefits
- **Automated:** No manual testing/building needed
- **Gating:** PRs can't merge without passing tests
- **Audit trail:** Every deployment is logged in GitHub
- **Fast feedback:** Get test results in ~2 minutes

### Usage
```bash
# Just push your code to GitHub
git push origin feature/my-feature

# GitHub Actions automatically:
# 1. Runs tests
# 2. Builds Docker image
# 3. Runs linting

# If all pass, you're ready for a PR review!
```

---

## 5. Full End-to-End Workflow

### Development (Local)
```bash
# 1. Create a feature branch
git checkout develop
git pull
git checkout -b feature/new-analytics

# 2. Edit scripts locally
# ... edit scripts/process_lake.py ...

# 3. Test with Docker Compose locally
docker-compose up

# 4. Commit and push
git add scripts/process_lake.py
git commit -m "feat: add regional aggregation"
git push -u origin feature/new-analytics
```

### CI/CD (Automated)
```
GitHub Actions triggers automatically:
  ✓ Test: Syntax check, imports, linting
  ✓ Docker Build: Build new image
  ✓ Await: Wait for PR review and approval
```

### Deployment (Production on Kubernetes)
```bash
# 1. Merge PR to main
git checkout main
git merge feature/new-analytics

# 2. GitHub Actions runs Deploy job
#    kubectl apply -f k8s/ (applies updated manifests)

# 3. Kubernetes deploys new pods with new Docker image
#    Old pods gradually replaced (rolling update)

# 4. Monitor with:
kubectl logs deployment/csa-data-process -f
```

---

## 6. Environment Progression

| Environment | Tool | Where | Purpose |
|-------------|------|-------|---------|
| Local dev   | Docker Compose | Your laptop | Fast iteration & testing |
| Staging     | Kubernetes | Dev cluster | Test production conditions |
| Production  | Kubernetes + CD | Prod cluster | Live Southwest Cameroon data ingest |

---

## 7. Key Features Enabled by DevOps Stack

- ✅ **Reproducibility:** Same container = same results everywhere
- ✅ **Scalability:** Kubernetes auto-scales if load increases
- ✅ **Safety:** CI tests prevent broken code from deploying
- ✅ **Monitoring:** Spark UI accessible via port-forward
- ✅ **Reliability:** Failed pods auto-restart, nodes auto-replace
- ✅ **History:** All deployments logged in GitHub Actions

---

## 8. Next Steps

1. **Docker Desktop:** Install Docker Desktop if not already done
2. **kubectl:** Install `kubectl` CLI for Kubernetes interaction
3. **Cluster:** Set up Kubernetes cluster (Minikube local, or cloud K8s)
4. **Registry:** Push Docker images to Docker Hub or cloud registry
5. **YAML secrets:** Add database credentials to Kubernetes secrets (not ConfigMap)

---

## 9. Troubleshooting

### "Container exited with code 1"
- Check logs: `docker logs <container-id>`
- Verify data/ directory exists and is writable

### "PySpark import fails in container"
- Verify requirements.txt includes pyspark, py4j
- Rebuild image: `docker build --no-cache -t regional-csa-data-lake:latest .`

### "Kubernetes pod stuck in Pending"
- Check resources: `kubectl describe pod <pod-name>`
- May need more CPU/memory in cluster

### "GitHub Actions test fails"
- View logs in GitHub Actions tab on PR
- Test locally first: `python -m py_compile scripts/ingest_to_bronze.py`
