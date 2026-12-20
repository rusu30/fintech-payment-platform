# Project 1 Plan — Fintech Payment Platform (DevOps Proof Project)

**Owner:** Sumedh Lokhande · **Started:** 20 Dec 2026 · **Budget:** ₹0 (free/local tools only)

## 1. Goal

Build one complete, honest, client-ready proof project that shows end-to-end
DevOps on a fintech-style system: build → test → scan → deploy → monitor →
break it → fix it. It supports Fiverr/Upwork profiles, the website Work
page, job applications, and the Production Down Hai YouTube channel.

**Honest scope (say this everywhere):** mock payments only. No real money,
no real UPI/bank integration, no NPCI internal details. The value is the
platform engineering around the app, which mirrors real production practice.

## 2. Architecture (target)

```
Developer ──push──▶ GitHub ──▶ Jenkins / GitHub Actions
                                  │ test · build image · Trivy scan
                                  ▼
                            Container registry
                                  │
   Git (Helm values) ──▶ Argo CD ──sync──▶ Kubernetes (kind/minikube local)
                                              ├─ payment-api (2+ replicas, HPA)
                                              ├─ Postgres (records)
                                              └─ NetworkPolicy, probes, limits
   Prometheus ──scrape /metrics──▶ Grafana dashboards + alerts
   JSON logs ──Filebeat──▶ Elasticsearch ──▶ Kibana dashboards
   Terraform: namespace + quotas (local) · AWS/EKS sketch for clients
   Ansible: server setup + hardening for VM-based deploys
```

## 3. Tools and why (interview-ready answers)

| Tool | Why it is here |
|---|---|
| Docker | Same image runs local, CI and Kubernetes — no "works on my machine" |
| Kubernetes + Helm | Self-healing, rolling updates, one values file per environment |
| Jenkins | Industry-standard CI; pipeline as code in `Jenkinsfile` |
| GitHub Actions | Free CI alternative; same checks on every push |
| Argo CD | GitOps: Git is the source of truth, cluster self-heals to match |
| Terraform | Infrastructure as code; namespace/quotas now, EKS sketch for AWS |
| Ansible | VM/server setup and hardening where Kubernetes is not used |
| Prometheus + Grafana | Metrics, dashboards, alerts before users complain |
| Kibana/ELK (Filebeat) | Structured JSON logs, searchable during incidents |
| Trivy | Image vulnerability scan gate in CI |
| Vault (documented) | Secrets management pattern; no real secrets in Git |

## 4. Build phases (day by day, fits 2–3 hrs/day)

- **Day 1 — Foundation (done in first build):** mock payment API + tests,
  Dockerfile, docker-compose (app + Postgres + Prometheus + Grafana),
  Kubernetes manifests, Helm chart, Jenkinsfile, GitHub Actions, Argo CD
  app, Terraform, Ansible, observability configs, README + runbooks.
- **Day 2 — Run it live (done 20 Dec 2026, native binaries):** payment API
  ran for real (8 mock payments, all SUCCESS), Prometheus 3.1.0 scraped it
  (`payments_created_total = 8`), Grafana 11.4.0 imported the project
  dashboard via API, `FAILURE_MODE=error/crash` incident demo captured,
  Helm lint + template verified, 5/5 tests pass. Evidence screenshots in
  `docs/screenshots/` (01–07), embedded in README with honest captions.
  Containers could not run in that VM (no `/dev/fuse`, OCI keyring blocked;
  Podman installed but `podman run` fails), so `docker compose up` +
  Grafana UI screenshot still pending a Docker machine.
- **Day 3 — Kubernetes live (pending Docker machine):** kind/minikube
  cluster, `helm install`, verify probes/HPA, break it with
  `FAILURE_MODE=crash` and `=oom`, record CrashLoopBackOff/OOMKilled
  fixes from the runbooks.
- **Day 4 — CI/CD live:** push to GitHub, Actions green, Trivy gate,
  Argo CD sync demo (change replica count in Git, watch cluster follow).
- **Day 5 — Polish & publish:** architecture diagram image, README
  screenshots, website Work page card, Upwork/Fiverr portfolio items,
  first YouTube episode.

## 5. Publishing plan

- **GitHub:** public repo `rusu30/fintech-payment-platform` (needs Sumedh's
  go-ahead + repo access before anything is pushed).
- **Website:** card on https://sumedhlokhande.in/work/ linking repo + video.
- **Upwork/Fiverr:** portfolio item with dashboard screenshot + repo link.
- **YouTube:** episode series in the 7 PM tutorial slot (see
  `docs/video-plan.md`); Shorts teasers at 5 PM from incident demos.

## 6. Project 2 outline (later — E-commerce Data & ML Platform)

Different domain, data/ML tools in their natural home:

- Orders data → **Dagster** pipelines (scheduling, failed-DAG re-runs,
  run-time/fault checks — Sumedh's monitoring-team experience)
- **Apache Superset** sales dashboards · **Kibana** log dashboards
- **Kubeflow** small ML model (next-day sales prediction)
- Same platform base: Kubernetes + Helm + Argo CD + Prometheus/Grafana

Start Project 2 only after Project 1 is published. One finished project
beats two half-finished ones.

## 7. Rules

- Zero budget: local/free tiers only; paid cloud only from client revenue.
- No fake clients, metrics, certifications or earnings — ever.
- Every part must be explainable by Sumedh in simple words before publish.
- Method everywhere: **Basics → Find the Bottleneck → Solution**.
