# Fintech Payment Platform — DevOps CI/CD Proof Project

A complete, production-style DevOps setup around a mock payment service:
**Docker → Jenkins/GitHub Actions → Trivy scan → Argo CD GitOps →
Kubernetes (Helm) → Prometheus/Grafana + Kibana monitoring**, with
Terraform, Ansible, and incident runbooks.

> **Honest note:** this is a learning/proof project. Payments are mocked —
> no real money, UPI or bank integration. The platform engineering
> (CI/CD, Kubernetes, observability, security, incident handling) is real
> and mirrors production practice.

Built by **Sumedh Lokhande** — SRE / Platform Engineer.
Portfolio: https://sumedhlokhande.in/work/ · YouTube: [@sumedhlokhande](https://youtube.com/@sumedhlokhande)

Method used in every runbook and video: **Basics → Find the Bottleneck → Solution**.

## Architecture

```mermaid
flowchart LR
    DEV[Developer] -->|git push| GH[GitHub]
    GH --> CI[Jenkins / GitHub Actions<br/>test · build · Trivy scan]
    CI --> REG[(Container registry)]
    GH -->|Helm values| ARGO[Argo CD<br/>GitOps sync]
    ARGO --> K8S[Kubernetes]
    REG --> K8S
    K8S --> API[payment-api<br/>2+ replicas · HPA · probes]
    API --> DB[(Postgres)]
    API -->|/metrics| PROM[Prometheus] --> GRAF[Grafana dashboards + alerts]
    API -->|JSON logs| FB[Filebeat] --> ELK[Elasticsearch / Kibana]
    TF[Terraform] -.->|namespace + quotas| K8S
    ANS[Ansible] -.->|server setup + hardening| VM[VM hosts]
```

## Tools and why

| Tool | Purpose in this project |
|---|---|
| Docker + Compose | Local run of app, Postgres, Prometheus, Grafana |
| Kubernetes + Helm | Deployment, probes, resource limits, HPA, NetworkPolicy |
| Jenkins | CI pipeline as code (`Jenkinsfile`) |
| GitHub Actions | Free CI on every push (`.github/workflows/ci.yml`) |
| Argo CD | GitOps deploy — cluster always matches Git |
| Trivy | Vulnerability scan gate in CI |
| Terraform | Namespace + resource quotas as code (AWS/EKS sketch included) |
| Ansible | Server provisioning and hardening playbook |
| Prometheus + Grafana | Metrics, dashboard JSON, alert rules |
| Kibana / Filebeat | Structured JSON log pipeline |
| Vault (documented) | Secrets pattern — no real secrets in Git |

## Quickstart (local, free)

```bash
docker compose up --build
# Create a mock payment
curl -X POST localhost:8080/payments -H 'Content-Type: application/json' \
  -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499,"currency":"INR"}'
curl localhost:8080/payments
curl localhost:8080/metrics
# Grafana: http://localhost:3000 (admin/admin, local only)
# Prometheus: http://localhost:9090
```

Run tests without Docker:

```bash
python3 -m unittest discover -s app/tests -v
```

## Kubernetes deploy

```bash
# Plain manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml -f k8s/deployment.yaml \
              -f k8s/service.yaml -f k8s/hpa.yaml -f k8s/networkpolicy.yaml
kubectl -n fintech get pods -w

# Or Helm (recommended)
helm install fintech-payment helm/fintech-payment -n fintech --create-namespace
```

GitOps: apply `argocd/application.yaml` on a cluster with Argo CD; after
that, deploys happen by changing Git, not by running kubectl.

## CI/CD flow

1. Push → Jenkins/GitHub Actions runs unit tests + YAML validation.
2. Docker image builds; **Trivy** fails the build on HIGH/CRITICAL CVEs.
3. Image pushes to registry (guarded — needs registry credentials).
4. Image tag bump in Helm values → **Argo CD** syncs Kubernetes.

## Monitoring

- App exposes Prometheus metrics at `/metrics` (payments, errors, uptime).
- Dashboard: `observability/grafana/payment-api-dashboard.json`.
- Alerts: `observability/prometheus/alerts.yml` (down, error rate, latency).
- Logs are structured JSON; Filebeat config in `observability/kibana/`.

## Incident demos and runbooks

The app can reproduce real production failures on purpose:

| Setting | What happens | Runbook |
|---|---|---|
| `FAILURE_MODE=crash` | Exits on startup → CrashLoopBackOff | docs/runbooks.md |
| `FAILURE_MODE=oom` | Memory leak → OOMKilled (exit 137) | docs/runbooks.md |
| `FAILURE_MODE=slow` | 3s payment latency | docs/runbooks.md |
| `FAILURE_MODE=error` | HTTP 500 on payments | docs/runbooks.md |

Each runbook follows **Basics → Find the Bottleneck → Solution** with the
exact `kubectl` commands used to diagnose and fix.

## Live-run evidence (20 Dec 2026)

Real run on a Linux VM: the payment API ran natively, Prometheus 3.1.0
scraped it, and Grafana 11.4.0 imported the project dashboard. Containers
could not run in that VM (no `/dev/fuse`, OCI keyring blocked), so
`docker compose up` and a live Kubernetes cluster are still to be captured
on a Docker machine — nothing below claims otherwise. Terminal images are
rendered from the real command output of that run.

![Payment API live run — 8 mock payments, all SUCCESS](docs/screenshots/01-payment-api-live.png)

*Payment API live: `POST /payments` returning HTTP 201 SUCCESS, health and
readiness probes green. Mock payments, no real money.*

![Prometheus metrics and structured JSON logs](docs/screenshots/02-metrics-and-json-logs.png)

*`/metrics` after the run (`payments_created_total 8`) and structured JSON
logs, ready for Kibana/ELK.*

![Prometheus scraping the payment API](docs/screenshots/03-prometheus-scrape.png)

*Prometheus 3.1.0 really scraping `payment-api`: query returns
`payments_created_total = 8`, target health up.*

![Grafana datasource and dashboard import](docs/screenshots/04-grafana-dashboard-import.png)

*Grafana 11.4.0 running natively: Prometheus datasource added and
`payment-api-dashboard.json` imported via API (HTTP 200). API-verified —
a Grafana UI screenshot comes with the Docker-machine phase.*

![Incident demo with FAILURE_MODE](docs/screenshots/05-incident-demo.png)

*Incident practice: `FAILURE_MODE=error` returns HTTP 500 and fails
readiness; `FAILURE_MODE=crash` exits with code 1 — the CrashLoopBackOff
scenario from the runbooks.*

![Mock payments chart from the live run](docs/screenshots/06-payments-chart.png)

*The 8 mock payments from the live run, total ₹10,386.*

![Helm lint, tests and YAML validation](docs/screenshots/07-helm-tests-validation.png)

*Helm chart lint-clean and rendering Service/Deployment/HPA, 5/5 app
tests passing, all 15 YAML/JSON configs valid.*

## What to look at first

1. `docs/runbooks.md` — CrashLoopBackOff, OOMKilled (137), 500 spike and
   slow-dependency fixes, each in Basics → Find the Bottleneck → Solution
   format with exact `kubectl` commands.
2. `docs/Fintech-Payment-Platform-Guide.pdf` — the full project guide in
   PDF form (architecture, setup, CI/CD, monitoring, security).
3. `observability/grafana/payment-api-dashboard.json` — import-ready
   Grafana dashboard; `observability/prometheus/alerts.yml` — alert rules.
4. `docs/video-plan.md` — the episode-by-episode video series that builds
   and breaks this platform live, one tool at a time.
5. [PC demo guide (Hinglish, screenshots ke saath)](docs/pc-demo-guide/PC-DEMO-GUIDE.md)
   — Windows PC par Docker Compose, Grafana dashboard aur Kubernetes demo
   step-by-step chalana; PDF version: `docs/pc-demo-guide/PC-DEMO-GUIDE.pdf`.
6. How I built this — every tool, why it was chosen, how it was
   configured and connected, and which commands are used and why:
   [English](docs/how-i-built-this/HOW-I-BUILT-THIS-EN.md) ·
   [Hinglish](docs/how-i-built-this/HOW-I-BUILT-THIS-HINGLISH.md).
   PDF versions: `docs/how-i-built-this/HOW-I-BUILT-THIS-EN.pdf` and
   `docs/how-i-built-this/HOW-I-BUILT-THIS-HINGLISH.pdf`.

## Project structure

```
app/            Mock payment API (Python stdlib only) + tests
k8s/            Plain Kubernetes manifests
helm/           Helm chart
argocd/         Argo CD Application (GitOps)
terraform/      Namespace/quotas as code + AWS sketch
ansible/        Server setup + hardening
observability/  Prometheus, Grafana, Kibana/Filebeat configs
docs/           Architecture, runbooks, security, video plan
Jenkinsfile     Jenkins CI pipeline
```

## Author

**Sumedh Lokhande** — SRE / Platform Engineer, Kubernetes in production.
Work & proof: https://sumedhlokhande.in/work/ ·
YouTube: https://youtube.com/@sumedhlokhande
