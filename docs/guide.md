# Fintech Payment Platform

## A Complete DevOps CI/CD Setup — Project Guide

**By Sumedh Lokhande — SRE / Platform Engineer**

Portfolio: sumedhlokhande.in/work · YouTube: @sumedhlokhande

Method: Basics → Find the Bottleneck → Solution

> Honest note: this is a learning and proof project. Payments are mocked —
> no real money, UPI, or bank integration. The platform engineering around
> the application — CI/CD, Kubernetes, GitOps, monitoring, security
> scanning, and incident handling — is real and mirrors production practice.

---

## 1. The Problem This Project Solves

Every fintech team faces the same questions. How does code reach production
safely? How do we know a payment service is healthy before users complain?
When a pod crashes at 2 AM, how fast can we find the cause and fix it?

This project answers those questions with a working system, not slides.
A small mock payment API is surrounded by the full production platform:
Docker, Jenkins and GitHub Actions CI, Trivy security scanning, Argo CD
GitOps deployment, Kubernetes with Helm, Prometheus and Grafana
monitoring, Kibana log analysis, Terraform infrastructure as code, and
Ansible server automation. It also reproduces real production incidents —
CrashLoopBackOff, OOMKilled, error spikes, slow dependencies — with
runbooks to fix each one.

## 2. Architecture

A developer pushes code to GitHub. Jenkins or GitHub Actions runs the unit
tests, builds the Docker image, and scans it with Trivy; a HIGH or CRITICAL
vulnerability fails the build. The image is pushed to a container registry.
Deployment is GitOps: Argo CD watches the Helm chart in Git and keeps the
Kubernetes cluster matching it, so every deploy is an auditable Git commit
and rollbacks are one revert away.

In Kubernetes, the payment API runs as a Deployment with two or more
replicas, liveness and readiness probes, CPU and memory requests and
limits, a Horizontal Pod Autoscaler, and a NetworkPolicy. Postgres holds
payment records. Prometheus scrapes the application's /metrics endpoint;
Grafana shows payments, error rate, and amount processed; alert rules fire
on downtime, error rate, and latency. The application writes structured
JSON logs, which Filebeat ships to Elasticsearch for Kibana dashboards.
Terraform manages the namespace and resource quotas as code, and Ansible
prepares and hardens virtual-machine hosts where Kubernetes is not used.

## 3. Tools and Why Each One Is Here

- **Docker** — the same image runs locally, in CI, and in Kubernetes. No "works on my machine".
- **Kubernetes + Helm** — self-healing, rolling updates, one values file per environment.
- **Jenkins** — industry-standard CI; the whole pipeline is code in the Jenkinsfile.
- **GitHub Actions** — free CI alternative running the same checks on every push.
- **Argo CD** — GitOps: Git is the source of truth and the cluster self-heals to match it.
- **Trivy** — image vulnerability scan gate inside CI, before anything deploys.
- **Terraform** — infrastructure as code; namespace and quotas today, an AWS EKS sketch for client budgets.
- **Ansible** — repeatable server setup and hardening for VM-based deployments.
- **Prometheus + Grafana** — metrics, dashboards, and alerts before users complain.
- **Kibana + Filebeat** — structured JSON logs, searchable during an incident.
- **Vault (documented pattern)** — secrets management; no real secrets ever enter Git.

## 4. The Application

The mock payment API is intentionally simple Python using only the standard
library — zero dependencies, easy to read and explain. Endpoints:
POST /payments creates a mock payment, GET /payments lists them,
GET /payments/<id> fetches one, GET /healthz and /readyz serve the
Kubernetes probes, and GET /metrics exposes Prometheus metrics. Every log
line is one JSON object with timestamp, level, service, and payment fields,
ready for Kibana. A FAILURE_MODE environment variable reproduces incidents
on purpose: crash, oom, slow, and error.

## 5. Setup — Local Run (Free)

Prerequisite: Docker. Then:

```
docker compose up --build
curl -X POST localhost:8080/payments -H 'Content-Type: application/json' \
  -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499}'
curl localhost:8080/payments
curl localhost:8080/metrics
```

Grafana opens at localhost:3000 and Prometheus at localhost:9090.
Tests run without Docker: python3 -m unittest discover -s app/tests -v

## 6. Setup — Kubernetes and GitOps

```
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml -f k8s/deployment.yaml \
              -f k8s/service.yaml -f k8s/hpa.yaml -f k8s/networkpolicy.yaml
kubectl -n fintech get pods -w
```

Or with Helm: helm install fintech-payment helm/fintech-payment
-n fintech --create-namespace. For GitOps, apply argocd/application.yaml
on a cluster running Argo CD; after that, deploys happen by changing Git,
not by running kubectl by hand.

## 7. CI/CD Flow

1. Push code. Jenkins or GitHub Actions runs unit tests and YAML validation.
2. The Docker image builds; Trivy fails the build on HIGH or CRITICAL CVEs.
3. The image pushes to the registry (guarded by registry credentials).
4. The image tag is bumped in Helm values; Argo CD syncs Kubernetes.
5. Probes confirm health; Prometheus and Grafana confirm behaviour.

## 8. Monitoring and Alerting

The application exposes payments_created_total, payments_amount_total,
http_requests_total, and http_errors_total. The Grafana dashboard JSON in
the repository shows payment rate, error rate, and totals. Alert rules
cover three cases: API down for one minute (critical), 5xx error rate
above threshold, and p95 latency above one second. Every alert links to
its runbook below. Logs are structured JSON; in Kibana, filtering
level:error and grouping by message usually reveals one root cause.

## 9. Incident Runbooks

### 9.1 CrashLoopBackOff

**Basics:** the pod starts, crashes, and Kubernetes restarts it with a
growing delay. Reproduce with FAILURE_MODE=crash.

**Find the Bottleneck:** kubectl -n fintech get pods shows
CrashLoopBackOff and climbing restarts. kubectl logs --previous shows the
last crash output — read it first, it names the cause. kubectl describe
pod shows exit code and events.

**Solution:** fix the named cause — bad config, missing secret, or app
bug — then redeploy through Git so Argo CD syncs, and watch the rollout
until pods stay Ready.

### 9.2 OOMKilled — Exit Code 137

**Basics:** the container exceeded its memory limit and the kernel killed
it. Reproduce with FAILURE_MODE=oom against the 256Mi limit.

**Find the Bottleneck:** kubectl describe pod shows Reason OOMKilled.
The Grafana memory graph separates a leak (memory only grows) from a
too-small limit (steady working set above the limit).

**Solution:** a leak means fix the code or roll back. A small limit means
raise requests and limits from observed usage, never from guesses.
Redeploy and confirm restarts stop and the memory graph flattens.

### 9.3 Failed Payment Spike — HTTP 500

**Basics:** payments fail and the error-rate alert fires. Reproduce with
FAILURE_MODE=error.

**Find the Bottleneck:** grep error logs, check http_errors_total, and in
Kibana group errors by message. One dominant message means one root
cause, usually a downstream dependency.

**Solution:** fix or restart the dependency; the readiness probe should
shed traffic meanwhile. Verify the Grafana error rate returns to zero
before closing the incident.

### 9.4 Slow Dependency — Latency

**Basics:** payments succeed but slowly; the p95 alert fires. Reproduce
with FAILURE_MODE=slow.

**Find the Bottleneck:** compare API latency with downstream latency,
check CPU with kubectl top pod, and review HPA events. Scaling fixes
CPU-bound slowness, not a slow dependency.

**Solution:** fix the dependency, add timeouts and circuit breaking at the
client, and scale replicas only when our own CPU is the bottleneck.

## 10. Security

The container runs as a non-root user with privilege escalation disabled
and all Linux capabilities dropped. Trivy gates the pipeline. A
NetworkPolicy restricts pod traffic. Resource limits and namespace quotas
contain leaks. No secrets live in Git — only a placeholder example; the
production pattern is Vault plus External Secrets syncing into Kubernetes.
Before any real deployment: TLS, authentication, rate limiting,
idempotency keys for payment creation, image signing, and backups with a
restore drill. The full checklist is in docs/security.md.

## 11. Live-Run Evidence (20 Dec 2026)

The platform was run for real on a Linux VM using native binaries: the
payment API created 8 mock payments (all SUCCESS, ₹10,386 total),
Prometheus 3.1.0 scraped it (`payments_created_total = 8`, target health
up), Grafana 11.4.0 imported the project dashboard via API, and the
`FAILURE_MODE=error/crash` incident demo was captured (HTTP 500, readiness
failing, crash exit code 1). Helm lint passed and 5/5 app tests pass.
Screenshots are in `docs/screenshots/` in the repository. Containers could
not run in that VM, so `docker compose up`, the Grafana UI screenshot, and
the live Kubernetes cluster capture are the next phase on a Docker
machine — no live-cluster claim is made before that.

## 12. What This Proves — and Next Steps

This project demonstrates end-to-end ownership: build, test, scan, deploy,
monitor, break, and fix a fintech-style platform using the same tools
production teams use — Kubernetes, Docker, Terraform, Ansible, Jenkins,
Argo CD, Prometheus, Grafana, and Kibana. A second project, an e-commerce
data and ML platform with Dagster, Superset, and Kubeflow, follows the
same platform base.

**Sumedh Lokhande** — SRE / Platform Engineer, Kubernetes in production.
Work and proof: sumedhlokhande.in/work · YouTube: @sumedhlokhande
