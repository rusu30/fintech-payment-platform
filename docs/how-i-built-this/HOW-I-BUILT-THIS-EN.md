# How I Built This — Fintech Payment Platform

**Author: Sumedh Lokhande — SRE / Platform Engineer**
**Date: 20 December 2026**

This document explains, step by step, how I built the Fintech Payment
Platform: which tool I used at each step, why I chose it, how I
configured it, how it connects to the other tools, and which commands
are used and why. It is written so that any engineer — or any client —
can follow the whole build from an empty folder to a monitored
Kubernetes deployment.

**Honest scope:** the payments are mocked. No real money moves, and
there is no real UPI or bank integration. The value of the project is
the platform engineering around the app — Docker, CI/CD, Kubernetes,
GitOps, monitoring, logging, security scanning and incident runbooks —
built the same way production systems are built. The full stack was
verified live on my Windows PC on 20 December 2026: Docker Compose
brought up the app, Postgres, Prometheus and Grafana; the Grafana
dashboard went live; and Kubernetes ran 2 pods in `1/1 Running` state.

**The whole project in one line:** payment app → packed in Docker →
tested and security-scanned by Jenkins / GitHub Actions → deployed to
Kubernetes by Argo CD → watched by Prometheus, Grafana and Kibana.
Method used everywhere: **Basics → Find the Bottleneck → Solution**.

---

## Step 1: The app first — a small mock payment API

**Tool:** Python 3, standard library only (`app/payment_api.py`).

**Why this choice:** the project is about DevOps, not about a complex
application. A small app with zero dependencies is easy to read, easy
to containerise, and easy to explain on a client call. There is no
framework to install, so the Docker image stays tiny and the tests run
anywhere Python runs.

**How it is configured:** the app reads two environment variables —
`PORT` (default 8080) and `FAILURE_MODE` (empty in normal use, see
Step 13). Payments are stored in memory; the Postgres container in
Docker Compose shows where real records would live.

**Endpoints, and why each one exists:**

| Endpoint | Why it exists |
|---|---|
| `POST /payments` | Create a mock payment. Body: payer, payee, amount, currency. Returns HTTP 201 with status SUCCESS. |
| `GET /payments` and `GET /payments/<id>` | List and fetch payments, so a demo can show what was created. |
| `GET /healthz` | Liveness probe target. Always 200 while the process is up. Kubernetes uses it to restart a hung pod. |
| `GET /readyz` | Readiness probe target. 200 only when the pod should receive traffic. Different job from liveness, so a different endpoint. |
| `GET /metrics` | Prometheus metrics in plain text: `payments_created_total`, `payments_amount_total`, `http_requests_total`, `http_errors_total`, `process_uptime_seconds`. |

**Logs:** every log line is one JSON object — timestamp, level,
service, message, plus fields like `payment_id` and `amount`. Why
JSON? Because Kibana can search fields (`level:error`,
`payment_id:pay_...`) during an incident. Plain-text logs cannot be
searched that way.

**Commands and why:**

```
python3 app/payment_api.py
```
Runs the app directly, without Docker — the fastest way to check the
code itself works before packaging it.

```
curl -X POST localhost:8080/payments -H 'Content-Type: application/json' \
  -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499,"currency":"INR"}'
```
Creates one mock payment. `curl` is used because it works on every
machine and shows the raw HTTP response — exactly what a client demo
needs.

**You should see:** HTTP 201, a payment id like `pay_...`, and
`"status": "SUCCESS"`.

![Payment API live run — 8 mock payments, all SUCCESS](screenshots/01-payment-api-live.png)

*You should see: payments returning SUCCESS, health and readiness
green. Mock payments, no real money.*

> **Client line:** "The application is deliberately small and
> dependency-free. The engineering value is in how it is built,
> deployed, secured and monitored — which is what I will show you."

---

## Step 2: Tests before anything else

**Tool:** Python `unittest` (`app/tests/test_payment_api.py`, 5 tests).

**Why:** CI is only meaningful if there is something to run. The tests
cover payment creation, validation errors (missing payer/payee, bad
amount), health/readiness, and the metrics output.

**How it connects:** the same test command runs locally, in Jenkins,
and in GitHub Actions. One command, three places — no drift between
"works on my machine" and CI.

**Command and why:**

```
python3 -m unittest discover -s app/tests -v
```
`-v` prints each test name, so a failure shows exactly which behaviour
broke instead of just a red exit code.

**You should see:** `Ran 5 tests ... OK`.

> **Client line:** "Every push runs the test suite first. If a test
> fails, nothing is built and nothing is deployed."

---

## Step 3: Docker — pack the app into an image

**Tool:** Docker (`Dockerfile`).

**Why:** Docker removes the "works on my machine" problem. The same
image runs on my PC, in CI, and in Kubernetes. What I test is exactly
what gets deployed.

**How it is configured, line by line:**

- `FROM cgr.dev/chainguard/python:latest` — the base image. See the
  Trivy story below; this choice was the fix for a real CI failure.
- `COPY --chown=65532:65532 app/payment_api.py ./payment_api.py` —
  only the app file goes into the image, owned by a non-root user.
- `USER 65532` — the container never runs as root. If the app is
  compromised, the attacker gets an unprivileged user, not the host.
- `ENV PORT=8080 PYTHONUNBUFFERED=1` — unbuffered output means logs
  appear immediately, which matters when you are watching an incident.
- `HEALTHCHECK ... urllib.request.urlopen('http://127.0.0.1:8080/healthz')`
  — Docker itself checks the app every 15 seconds. It uses Python
  because the minimal image has no shell and no `wget`/`curl`.
- `ENTRYPOINT ["/usr/bin/python", "payment_api.py"]` — exec form, so
  the app is PID 1 and receives stop signals directly.

**The Trivy story (a real failure, fixed properly):** the first CI
run failed the Trivy security gate — the original Alpine-based Python
image carried HIGH/CRITICAL vulnerabilities. Updating to a newer
Alpine still failed. Instead of weakening the scan, I switched the
base image to Chainguard's minimal Python image: no shell, no package
manager, rebuilt continuously with patched packages. The strict gate
then passed. Lesson: when the security scan fails, fix the image —
do not silence the scanner.

**Commands and why:**

```
docker build -t fintech-payment-api:local .
```
Builds the image and tags it `fintech-payment-api:local`. The
Kubernetes manifests reference exactly this tag, and
`imagePullPolicy: IfNotPresent` tells Kubernetes to use the local
image instead of pulling from a registry — that is what makes the
local demo work without a registry account.

```
docker run --rm -p 8080:8080 fintech-payment-api:local
```
Runs one container and maps port 8080, to prove the image works on
its own before Compose or Kubernetes enter the picture.

**You should see:** the JSON log line `payment-api listening` and
`curl localhost:8080/healthz` returning `{"status": "ok"}`.

> **Client line:** "The image is minimal, non-root and health-checked.
> Our CI security scan failed on the first base image, so I replaced
> the base image — the scan gate itself was never weakened."

---

## Step 4: Docker Compose — the whole local stack in one command

**Tool:** Docker Compose (`docker-compose.yml`).

**Why:** a payment platform is never just the app. Compose starts the
app, its database, metrics and dashboards together, the same way on
any machine, with one command. It is the local/demo environment;
Kubernetes is the production-style environment.

**How it is configured — four services:**

| Service | Image / build | Port | Role |
|---|---|---|---|
| `payment-api` | built from `Dockerfile`, tagged `fintech-payment-api:local` | 8080 | The mock payment app |
| `db` | `postgres:16-alpine` | internal | Where real payment records would live |
| `prometheus` | `prom/prometheus:latest` | 9090 | Scrapes `/metrics` every 15 seconds |
| `grafana` | `grafana/grafana:latest` | 3000 | Dashboards (admin/admin, local only) |

**How they connect:** Compose puts all services on one private
network where each service name works as a hostname. That is why
Prometheus scrapes `payment-api:8080` and Grafana's datasource URL is
`http://prometheus:9090` — inside Docker, containers find each other
by service name, not by `localhost`. This is the single most common
beginner trap: `localhost` inside a container means the container
itself.

**Key settings and why:**

- `depends_on: db: condition: service_healthy` — the app waits until
  Postgres passes its `pg_isready` healthcheck. Starting order alone
  is not enough; the database must be ready to accept connections.
- `restart: unless-stopped` — the app comes back after a Docker
  restart, like it would in production.
- `FAILURE_MODE: "${FAILURE_MODE:-}"` — incident demos are switched
  on from the shell without editing files.
- `pgdata` volume — database data survives container restarts.
- Prometheus config is mounted read-only (`:ro`) from
  `observability/prometheus/prometheus.yml`, so the repo file is the
  single source of truth.

**Commands and why:**

```
docker compose up --build
```
Builds the app image and starts all four services in the foreground,
streaming logs. Best for the first run, when you want to watch
everything come up.

```
docker compose up -d
```
`-d` means detached: services run in the background and the terminal
stays free for the next commands. This is the everyday form.

```
docker compose ps
docker compose logs -f payment-api
docker compose down
```
`ps` shows what is running and healthy. `logs -f` follows the app's
JSON logs live — the first place to look when a payment fails.
`down` stops and removes the containers cleanly.

**You should see:** all four containers `Started` / `Healthy`.

![Docker Compose up — all services started](screenshots/08-compose-up.png)

*You should see: payment-api, db, prometheus and grafana all Started
or Healthy after `docker compose up -d`.*

> **Client line:** "One command brings up the app, database, metrics
> and dashboards together — the same stack every time, on any
> machine."

---

## Step 5: Kubernetes manifests — production-style deployment

**Tool:** Kubernetes, plain YAML manifests in `k8s/`.

**Why:** Compose runs containers on one machine. Kubernetes is the
manager that keeps the app alive in production: if a pod crashes, it
starts a new one; if load grows, it adds replicas; if a new version
is bad, it rolls back. Each manifest file has one job:

| File | What it does | Why it is configured this way |
|---|---|---|
| `namespace.yaml` | Creates the `fintech` namespace | A separate room for this platform. Every command needs `-n fintech`; forgetting it shows "No resources found" — the classic first mistake. |
| `configmap.yaml` | `PORT` and `FAILURE_MODE` settings | Config lives outside the image, so behaviour changes without a rebuild. `FAILURE_MODE` stays empty in normal deploys. |
| `deployment.yaml` | 2 replicas of the app | Two copies, so one pod can die without downtime. |
| `service.yaml` | Stable address `payment-api`, port 80 → 8080 | Pods come and go with changing IPs; the Service name never changes. Type `ClusterIP` means internal-only — nothing is exposed publicly by accident. |
| `hpa.yaml` | HorizontalPodAutoscaler, 2–6 replicas at 70% CPU | Load spike? Kubernetes adds pods automatically, then scales back down. |
| `networkpolicy.yaml` | Default-deny style traffic rules | Only same-namespace traffic may reach the app on 8080; egress is limited to DNS and the same namespace. A compromised pod cannot freely call out. |
| `secret.example.yaml` | Placeholder only — never applied | Shows the shape of the Secret. Real secrets belong in Vault / External Secrets, never in Git. |

**Deployment settings that matter, and why:**

- **Probes:** liveness `GET /healthz` every 10s restarts a hung
  process; readiness `GET /readyz` every 5s removes an unready pod
  from traffic without killing it. Two different jobs, two endpoints
  (Step 1).
- **Resources:** requests `100m` CPU / `128Mi` memory (what the pod is
  guaranteed), limits `500m` / `256Mi` (the ceiling). Limits turn a
  memory leak into one contained OOMKilled pod instead of a dead node.
- **Security context:** `runAsNonRoot: true`,
  `allowPrivilegeEscalation: false`, `capabilities: drop: ["ALL"]`.
  The pod runs with the least privilege possible.
- **Prometheus annotations:** `prometheus.io/scrape: "true"`, port
  8080, path `/metrics` — Prometheus discovers the pod automatically.
- **Optional secret:** `DATABASE_URL` is read from a Secret with
  `optional: true`, so the demo runs without real credentials while
  the production pattern stays visible.

**Commands and why:**

```
docker build -t fintech-payment-api:local .
```
The image must exist locally first, because the Deployment references
`fintech-payment-api:local` with `imagePullPolicy: IfNotPresent`.
Skipping this step is what causes `ImagePullBackOff`.

```
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```
`apply` means "make the cluster match this file" — it creates or
updates as needed, so it is safe to re-run. The files are applied one
by one on purpose: the whole `k8s/` folder is never applied at once,
because `secret.example.yaml` must not be applied.

```
kubectl get pods -n fintech
```
The health check of the deployment. `-n fintech` selects the
namespace; without it you are looking in the wrong room.

```
kubectl port-forward -n fintech svc/payment-api 8081:80
```
The Service is internal-only, so port-forward tunnels it to
`localhost:8081` on my PC for testing. Then
`curl http://localhost:8081/healthz` should return `{"status": "ok"}`.

```
kubectl delete pod -n fintech -l app=payment-api --wait=false
kubectl get pods -n fintech -w
```
The self-healing demo: delete a pod and watch Kubernetes start a
replacement within seconds. `-w` watches live. This is the moment
clients understand what Kubernetes is for.

**You should see:** 2 pods, `1/1 Running`, `RESTARTS 0` — verified on
my Windows PC on 20 December 2026 (Docker Desktop Kubernetes, kubeadm,
1 node, v1.36.1).

![Kubernetes pods running](screenshots/11-kubernetes-pods-running.png)

*You should see: two payment-api pods, 1/1 Running, after applying
the four manifests.*

> **Client line:** "Two replicas with health probes, resource limits
> and least-privilege security. Delete a pod and Kubernetes replaces
> it automatically — payments do not stop."

---

## Step 6: Helm — package the manifests

**Tool:** Helm chart in `helm/fintech-payment/`.

**Why:** plain manifests hard-code values like replica count and image
tag. Helm turns them into a chart with a `values.yaml`, so the same
chart deploys to dev, staging and production with different values —
and Argo CD (Step 9) can deploy it from Git.

**How it is configured:** `Chart.yaml` names the chart
(`fintech-payment`, version 0.1.0). `values.yaml` holds the knobs:
`replicaCount: 2`, image repository/tag/pullPolicy, service type and
port, resource requests/limits, `config.failureMode`, and
autoscaling (enabled, 2–6 replicas, 70% CPU). Templates in
`templates/` render the Deployment, Service and HPA from those values.

**Commands and why:**

```
helm lint helm/fintech-payment
```
Checks the chart for errors before anything reaches a cluster.

```
helm template fintech-payment helm/fintech-payment
```
Prints the exact YAML Helm would apply. Always read the rendered
output before installing — no surprises in production.

```
helm install fintech-payment helm/fintech-payment -n fintech --create-namespace
```
Installs the chart, creating the namespace if needed. Upgrades later
are `helm upgrade` with new values; rollback is `helm rollback`.

**You should see:** lint passing and the template rendering Service,
Deployment and HPA.

![Helm lint, tests and YAML validation](screenshots/07-helm-tests-validation.png)

*You should see: Helm chart lint-clean, 5/5 tests passing, all
YAML/JSON configs valid.*

> **Client line:** "Helm packages the deployment so one values file
> per environment controls replicas, image tag and resources —
> deploys become a one-line change in Git."

---

## Step 7: Jenkins — CI pipeline as code

**Tool:** Jenkins (`Jenkinsfile`).

**Why:** Jenkins is the industry-standard CI server in many client
environments. The pipeline is code in the repo, so it is reviewed,
versioned and reproducible — not clicks in a UI that nobody can
recreate.

**How it is configured — five stages:**

1. **Test** — `python3 -m unittest discover -s app/tests -v`. Fail
   fast: broken code never reaches the build stage.
2. **Build image** — `docker build -t fintech-payment-api:${BUILD_NUMBER} .`
   Every build gets a unique, traceable tag.
3. **Security scan (Trivy)** — `trivy image --severity HIGH,CRITICAL
   --exit-code 1 ...`. A vulnerable image fails the pipeline here,
   before it can be pushed or deployed.
4. **Push image** — guarded: it only runs when `REGISTRY_URL` and
   registry credentials exist in Jenkins. On a free local Jenkins the
   pipeline still goes green; with a real registry it logs in with
   `--password-stdin` (password never appears in the command line or
   logs) and pushes.
5. **GitOps handoff** — prints the instruction Argo CD follows: bump
   `image.tag` in the Helm values in Git. Jenkins never deploys
   directly to the cluster; Git does.

A `post { always }` block removes the local image after every run, so
the Jenkins agent disk does not fill up.

**How it connects:** GitHub holds the code → Jenkins tests, builds
and scans → registry stores the image → a Git commit bumps the Helm
tag → Argo CD syncs Kubernetes. Each tool does one job.

> **Client line:** "The Jenkins pipeline tests, builds and
> security-scans every change. Deployment itself happens through Git,
> so every release is auditable and reversible."

---

## Step 8: GitHub Actions + Trivy — free CI on every push

**Tool:** GitHub Actions (`.github/workflows/ci.yml`) and Trivy.

**Why both Jenkins and Actions?** Clients use one or the other.
Actions runs free on every push and pull request, so the public repo
always shows a green or red result. Jenkins shows the same pipeline
for self-hosted environments. The checks are identical.

**How it is configured:** on push to `main` and on pull requests, one
job runs on `ubuntu-latest`: checkout, set up Python 3.12, run unit
tests, validate all Kubernetes/Helm YAML with
`scripts/validate_yaml.py`, build the Docker image tagged with the
commit SHA, then scan it with Trivy.

**Trivy settings and why:** `severity: HIGH,CRITICAL` with
`exit-code: "1"` fails the build on serious vulnerabilities.
`ignore-unfixed: true` is standard practice: a CVE with no patch
available yet should not block every build forever, but anything
fixable must be fixed. As Step 3 describes, the first runs failed
this gate honestly, and the fix was a cleaner base image — the gate
stayed strict.

**Commands and why (local equivalents):**

```
python3 scripts/validate_yaml.py
```
Catches broken YAML before Kubernetes does. A typo in a manifest
should fail in CI, not during a 2 AM deploy.

```
trivy image --severity HIGH,CRITICAL --exit-code 1 fintech-payment-api:local
```
The same scan CI runs, runnable locally before pushing.

**You should see:** the Actions tab showing a green CI run — tests,
YAML validation, build and Trivy scan all passing.

> **Client line:** "Every push is tested, validated and
> vulnerability-scanned automatically. A red pipeline means the
> change does not ship — no exceptions, no manual override."

---

## Step 9: Argo CD — GitOps deployment

**Tool:** Argo CD (`argocd/application.yaml`).

**Why:** if engineers deploy with `kubectl` by hand, nobody knows
what is actually running or how it got there. GitOps makes Git the
single source of truth: Argo CD continuously compares the cluster
with the repo and syncs any difference.

**How it is configured:** one `Application` resource points Argo CD
at this repo (`path: helm/fintech-payment`, branch `main`) and at the
`fintech` namespace. `syncPolicy.automated` with `prune: true`
(deleted-in-Git means deleted-in-cluster) and `selfHeal: true`
(manual changes in the cluster are reverted to match Git).
`CreateNamespace=true` creates the namespace on first sync.

**How it connects:** CI builds and scans the image → the image tag is
bumped in `helm/fintech-payment/values.yaml` → that commit is the
deploy. Rollback is `git revert`. The audit trail is the Git history.

**Command and why:**

```
kubectl apply -f argocd/application.yaml
```
Run once, on a cluster where Argo CD is installed. After that,
deploys happen by changing Git, not by running kubectl.

> **Client line:** "The cluster always matches Git. Every deploy is a
> commit, every rollback is a revert, and manual drift corrects
> itself."

---

## Step 10: Terraform — infrastructure as code

**Tool:** Terraform (`terraform/`).

**Why:** namespaces, quotas and cloud resources created by clicking
cannot be reviewed or recreated. Terraform declares them in code, so
the same platform can be rebuilt identically anywhere.

**How it is configured:** the `kubernetes` provider points at the
local kubeconfig (`~/.kube/config` by default). It creates the
`fintech` namespace with labels and a `ResourceQuota`: requests
capped at 2 CPU / 2Gi memory, limits at 4 CPU / 4Gi, maximum 20 pods.
Quotas stop one team's runaway deployment from starving the cluster.
Variables (`variables.tf`) parameterise kubeconfig path, namespace
and environment; `outputs.tf` reports the created namespace.
`aws.tf.example` sketches how the same platform maps to AWS EKS when a
client budget exists — it is an example, never applied, and the
default setup creates no paid cloud resources.

**Commands and why:**

```
terraform init
terraform validate
terraform plan
terraform apply
```
`init` downloads the provider. `validate` checks syntax without
touching anything. `plan` shows exactly what will change — always
read the plan before `apply` makes it real.

> **Client line:** "Infrastructure is code: namespace and resource
> quotas are declared, reviewed and reproducible — and the same
> pattern extends to AWS EKS when you are ready."

---

## Step 11: Ansible — server setup and hardening

**Tool:** Ansible (`ansible/site.yml`, `ansible/inventory.example.ini`).

**Why:** not every client runs Kubernetes. For VM-based deployments,
Ansible prepares and hardens servers the same way every time, instead
of one engineer following a wiki page from memory.

**How it is configured:** the playbook targets the `app_servers`
group from the inventory (example IP only — real inventories and keys
are never committed). Tasks: update the apt cache, install base
packages (`curl`, `ca-certificates`, `gnupg`, `ufw`, `fail2ban`),
install Docker and `kubectl` (each guarded by `creates:` so re-runs
are idempotent — running the playbook twice changes nothing the
second time), open only SSH/HTTP/HTTPS in the `ufw` firewall with a
default-deny policy, and disable SSH password login so only key-based
login works. A handler restarts SSH only when the config changed.

**Command and why:**

```
ansible-playbook -i inventory.ini site.yml
```
One command prepares a fresh Ubuntu server to run this platform.
`-i` selects the inventory — which servers, which user.

> **Client line:** "For VM environments, one Ansible run installs
> Docker and kubectl, locks the firewall to three ports, and switches
> SSH to key-only login — identically on every server."

---

## Step 12: Prometheus, Grafana, Kibana — monitoring and logs

**Tools:** Prometheus (`observability/prometheus/`), Grafana
(`observability/grafana/payment-api-dashboard.json`), Filebeat +
Kibana (`observability/kibana/filebeat.yml`).

**Why:** a system you cannot see is a system you cannot operate.
Metrics answer "how many, how fast, how many errors"; logs answer
"what exactly happened". Production needs both.

**Prometheus — how it is configured:** `prometheus.yml` scrapes the
`payment-api` job at `payment-api:8080/metrics` every 15 seconds
(service-name addressing inside Docker, Step 4; pod annotations in
Kubernetes, Step 5). `alerts.yml` defines three alerts, each linked
to a runbook: `PaymentApiDown` (`up == 0` for 1 minute, critical),
`PaymentErrorRateHigh` (5xx rate above threshold for 2 minutes), and
`PaymentLatencyHigh` (p95 latency above 1 second).

**Grafana — how it is configured:** the dashboard is a JSON file in
the repo, imported through Dashboards → New → Import, so it is
versioned like code. Panels show payments created, payment rate,
HTTP 5xx rate and mock amount processed. The datasource is Prometheus
at `http://prometheus:9090` — the container-network address, not
`localhost:9090` (that address is for my browser only). One practical
note from the live setup: the dashboard JSON must reference the
datasource that actually exists in Grafana; a fixed import file is
kept with the PC demo guide for exactly this reason.

**Kibana/Filebeat — how it is configured:** Filebeat reads the
payment-api container logs, decodes the JSON fields into a `payment`
object (`decode_json_fields`), and ships them to Elasticsearch;
Kibana is the search UI on top. Because the app logs structured JSON
from Step 1, there is no fragile text parsing — filtering
`level:error` just works.

**Commands and why:**

```
curl localhost:8080/metrics
```
Shows the raw numbers Prometheus scrapes. If this page is wrong, the
dashboard will be wrong — check the source first.

```
docker compose logs -f payment-api
kubectl logs -n fintech -l app=payment-api -f
```
Live logs in Compose and in Kubernetes. `-l app=payment-api` selects
by label, so it follows whichever pods currently exist.

**You should see:** Prometheus target health `up`, the Grafana
dashboard panels filling after payments are created, and the
datasource test returning green.

![Metrics and structured JSON logs](screenshots/02-metrics-and-json-logs.png)

*You should see: `payments_created_total` counting up and JSON log
lines ready for Kibana.*

![Prometheus scraping the payment API](screenshots/03-prometheus-scrape.png)

*You should see: Prometheus scraping payment-api, target health up.*

![Grafana connected to Prometheus](screenshots/09-grafana-prometheus-connected.png)

*You should see: "Successfully queried the Prometheus API" after
Save & test — Grafana and Prometheus are connected.*

![Grafana dashboard live](screenshots/10-grafana-dashboard.png)

*You should see: the Fintech Payment API dashboard live in Grafana —
payments, rate, errors and amount panels.*

> **Client line:** "Metrics, dashboards, alerts and searchable logs
> are built in from day one. When something breaks, we see it on the
> dashboard before your users report it."

---

## Step 13: Incident runbooks — break it on purpose, fix it by the book

**Tool:** the app's `FAILURE_MODE` switch plus `docs/runbooks.md`.

**Why:** anyone can deploy a healthy app. Production skill is fixing
a broken one calmly, with a method. So the app can reproduce the four
classic production failures on demand:

| Setting | What happens | Production incident |
|---|---|---|
| `FAILURE_MODE=crash` | Exits on startup | CrashLoopBackOff |
| `FAILURE_MODE=oom` | Allocates memory until the 256Mi limit kills it | OOMKilled, exit code 137 |
| `FAILURE_MODE=slow` | 3-second payment latency | Slow dependency, latency alert |
| `FAILURE_MODE=error` | HTTP 500 on payments, readiness fails | Failed-payment spike, error-rate alert |

Each runbook follows **Basics → Find the Bottleneck → Solution** with
the exact investigation commands, in the order I use them:

```
kubectl get pods -n fintech
kubectl describe pod -n fintech <pod>
kubectl logs -n fintech <pod> --previous
kubectl get events -n fintech --sort-by=.lastTimestamp
kubectl top pods -n fintech
```
`get pods` shows the symptom (CrashLoopBackOff, restarts climbing).
`describe` shows exit codes and events. `logs --previous` shows the
last crash's own words — the single most useful command in a
CrashLoopBackOff. `events` shows what the cluster did. `top` shows
whether memory or CPU is the bottleneck (leak versus too-small limit
is the OOMKilled decision). The fix is then made in config or code
and redeployed through Git, and `kubectl rollout status` confirms
recovery.

**You should see:** `FAILURE_MODE=error` returning HTTP 500 with
readiness 503, and `FAILURE_MODE=crash` exiting with code 1 — then
both recovering when the setting is removed.

![Incident demo with FAILURE_MODE](screenshots/05-incident-demo.png)

*You should see: error mode returning 500 and crash mode exiting —
the incidents the runbooks fix.*

> **Client line:** "I practise incidents before they happen. Each
> failure mode has a written runbook with the exact commands, so a
> 2 AM page gets a method, not panic."

---

## Step 14: Security checklist

**Reference:** `docs/security.md`.

**Implemented in this project:** non-root container and pod,
`allowPrivilegeEscalation: false`, all capabilities dropped, Trivy
HIGH/CRITICAL gate in both CI systems, default-deny style
NetworkPolicy, resource limits and quotas, and no secrets in Git —
only a placeholder example file. The documented production pattern
for secrets is HashiCorp Vault with External Secrets Operator syncing
into Kubernetes Secrets; the app only ever reads environment
variables.

**Before any real deployment:** TLS on ingress, real authentication
and rate limiting on `/payments`, idempotency keys for payment
creation, image signing with cosign, Pod Security Standards,
audit logging, and Postgres backup/restore drills. These are listed
openly in the repo — documented next steps, not hidden gaps.

> **Client line:** "Security is in the pipeline and the manifests,
> not added later: scanned images, least-privilege pods, network
> policies, and no secrets in Git."

---

## Step 15: Publishing — proof a client can verify

**Steps taken on 20 December 2026:**

1. Public GitHub repository:
   https://github.com/rusu30/fintech-payment-platform — README with
   architecture diagram, tools-and-why table, live-run screenshots,
   PDF guide, PC demo guide, and this document in English and
   Hinglish versions.
2. CI green on GitHub Actions, including the Trivy gate (Step 8).
3. Website Work page card: https://sumedhlokhande.in/work/
4. Upwork portfolio item with cover image and PDF guide; Fiverr gig
   gallery image.
5. Launch posts on Facebook (personal profile), Instagram and X.
6. Live verification on my Windows PC the same evening: Compose
   stack up, Grafana dashboard live, Kubernetes 2 pods `1/1 Running`.

Everything above is checkable by opening the links. Nothing claims
real payments, real clients or production traffic.

> **Client line:** "Do not take my word for it — open the repo, read
> the runbooks, watch the pipeline. The proof is public."

---

## Command cheat-sheet (what I run, and why)

| Command | Why |
|---|---|
| `python3 -m unittest discover -s app/tests -v` | Prove the code works before building anything |
| `docker build -t fintech-payment-api:local .` | Build the exact image Kubernetes will run |
| `docker compose up -d` | Whole local stack in the background |
| `docker compose logs -f payment-api` | Watch JSON logs live |
| `kubectl apply -f k8s/<file>.yaml` | Make the cluster match the file (never the secret example) |
| `kubectl get pods -n fintech` | First check: what is running, what is broken |
| `kubectl describe pod -n fintech <pod>` | Exit codes and events — why a pod died |
| `kubectl logs -n fintech <pod> --previous` | The last crash's own log lines |
| `kubectl top pods -n fintech` | CPU/memory — leak or small limit? |
| `kubectl port-forward -n fintech svc/payment-api 8081:80` | Reach the internal Service from my PC |
| `helm lint` / `helm template` / `helm install` | Check, preview, then deploy the chart |
| `terraform plan` before `terraform apply` | Read every infrastructure change before it happens |
| `ansible-playbook -i inventory.ini site.yml` | Prepare and harden a server in one run |
| `trivy image --severity HIGH,CRITICAL --exit-code 1 <image>` | The security gate, runnable locally |

**Basics → Find the Bottleneck → Solution.**

*Sumedh Lokhande — SRE / Platform Engineer · https://sumedhlokhande.in/work/ · YouTube: https://youtube.com/@sumedhlokhande*
