# FreshMart Supermarket Management System — DevOps Integrated Situation

Complete end-to-end DevOps solution for FreshMart (Nyarugenge, Gasabo, and Kicukiro branches in Kigali), eliminating environment drift, manual deployment errors, late security discovery, and cashier downtime.

## Project Layout
- `database/init.sql` — PostgreSQL schema and initial seed data for Kigali branches.
- `backend/` — FastAPI REST API (`POS`, `Inventory`, `Loyalty`, `Supplier Orders`, `Daily Sales`), `pytest` unit/integration tests, and `Dockerfile`.
- `frontend/` — Web frontend, Nginx reverse-proxy config, and `Dockerfile`.
- `docker-compose.yml` & `.env.example` — Multi-container local & branch orchestration.
- `Jenkinsfile` — Declarative CI/CD pipeline (Build, SAST with Bandit/Trivy, Automated Tests, Zero-Downtime Deployment).
- `.github/workflows/release.yml` — GitHub Actions CI, SAST, container publishing, and automated GitHub Releases.
- `k8s/` — Kubernetes manifests for Minikube with zero-downtime `RollingUpdate` strategy.
- `helm/freshmart/` — Parameterized Helm chart for multi-branch deployments.
