# Architecture — Fintech Payment Platform

## Basics

One small mock payment API, surrounded by the full production platform:
CI/CD, GitOps, Kubernetes, monitoring, logging, security scanning, IaC.

- **App** (`app/payment_api.py`): Python standard library only. Endpoints
  `/payments`, `/healthz`, `/readyz`, `/metrics`. Structured JSON logs.
  In-memory records; Postgres in Compose shows where records would live.
- **Delivery**: Jenkins or GitHub Actions → test → build → Trivy scan →
  registry → Argo CD syncs Helm chart from Git.
- **Runtime**: Kubernetes Deployment (2 replicas, probes, resource
  requests/limits, non-root), Service, HPA, NetworkPolicy.
- **Observability**: Prometheus scrapes `/metrics`; Grafana dashboard;
  alert rules link to runbooks. JSON logs → Filebeat → Kibana.
- **IaC**: Terraform owns namespace + quotas; Ansible owns VM setup.

## Design choices a client may ask about

- **Why probes?** Liveness restarts a hung process; readiness stops
  traffic to a pod that cannot serve. Different jobs, different endpoints.
- **Why resource limits?** One leaking pod must not kill the node.
  Limits turn a leak into a contained OOMKilled we can diagnose.
- **Why GitOps?** Every deploy is a Git commit: auditable, revertible,
  and the cluster self-heals back to the declared state.
- **Why scan in CI?** Cheapest place to stop a vulnerable image is
  before it ever reaches the cluster.
- **Why structured logs?** JSON fields (payment_id, amount, level) are
  searchable in Kibana during an incident; plain text is not.

## Scaling notes

Stateless API replicas scale horizontally behind the Service; HPA adds
pods on CPU. Real payment records would move to Postgres with connection
pooling; idempotency keys would be added to `POST /payments` before any
real-money use. Those are documented next steps, not hidden gaps.
