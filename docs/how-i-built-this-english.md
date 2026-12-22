# Fintech Payment Platform — Step by Step (English)

This is a mock payment application. There is no real money, UPI, or bank connection. The platform engineering around it is real: containers, Kubernetes, Helm, CI, GitOps, monitoring, alerts, and runbooks.

![Architecture](images/architecture-diagram.svg)

## Prerequisites

| Item | Minimum | Recommended | Notes |
|---|---|---|---|
| Operating system | Windows 10/11 with WSL2, macOS, or Linux | Windows 11 + WSL2 or Ubuntu 22.04+ | Docker Desktop on Windows needs WSL2 |
| RAM | 8 GB | 16 GB | Docker Compose runs the app, Postgres, Prometheus, and Grafana |
| Disk | 10 GB free | 20 GB free | For container images and volumes |
| Docker | 24+ | Latest stable | Includes Docker Compose v2 |
| Git | 2.40+ | Latest | For cloning and pushing |
| kubectl | 1.28+ | Match the cluster's minor version | Needed only for the Kubernetes steps |
| Helm | 3.12+ | 3.16+ | For chart linting and templating |
| Python | 3.11+ | 3.12 | Needed only for running tests locally |
| Terraform | 1.5+ | Latest | Optional; used for plan/validate only |
| Ansible | 2.15+ | Latest | Optional; Linux/WSL only |

## Full Map

| Tool | Work | Install Link |
|---|---|---|
| Docker Desktop | Runs the app in containers | https://www.docker.com/products/docker-desktop/ |
| Git | Downloads code and tracks versions | https://git-scm.com/downloads |
| VS Code | Edits files | https://code.visualstudio.com/download |
| kubectl | Talks to Kubernetes | https://kubernetes.io/docs/tasks/tools/ |
| Helm | Packages Kubernetes files as one chart | https://helm.sh/docs/intro/install/ |
| Prometheus | Stores metric data | https://prometheus.io/download/ |
| Grafana | Draws graphs from metrics | https://grafana.com/docs/grafana/latest/setup-grafana/installation/ |
| Jenkins | CI pipeline: test, build, scan | https://www.jenkins.io/download/ |
| GitHub Actions | Runs CI on every push | https://docs.github.com/en/actions |
| Argo CD | GitOps: keeps the cluster in sync with Git | https://argo-cd.readthedocs.io/en/stable/getting_started/ |
| Terraform | Manages infrastructure from code files | https://developer.hashicorp.com/terraform/install |
| Ansible | Automates server setup | https://docs.ansible.com/ansible/latest/installation_guide/ |
| Kibana + Filebeat | Makes logs searchable | https://www.elastic.co/guide/en/kibana/current/install.html |

## Step 1: Install tools

- 🎯 Goal: Install Docker, Git, VS Code, kubectl, and Helm
- 🛠 Tool: Docker runs the app; Git downloads the code; VS Code edits files; kubectl talks to Kubernetes; Helm packages the Kubernetes files
- 🔗 Install links: Docker https://www.docker.com/products/docker-desktop/ | Git https://git-scm.com/downloads | VS Code https://code.visualstudio.com/download | kubectl https://kubernetes.io/docs/tasks/tools/ | Helm https://helm.sh/docs/intro/install/
- ⌨️ Command:

```bash
docker --version && git --version && kubectl version --client && helm version
```

- 💡 Command meaning: `--version` prints the version number. `&&` runs the next command only if the previous one succeeded.
- 📺 Expected output: The versions are printed for Docker 27.x, Git 2.x, the kubectl client v1.32.x, and Helm v3.16.x.

![Step 1 screenshot](images/step01-versions.svg)

- ✅ How to know it worked: All four versions print with no error.
- ❌ Common mistake: Docker is not running. Open Docker Desktop first and wait for the green whale icon.

## Step 2: Download the project

- 🎯 Goal: Clone the GitHub repository to your computer
- 🛠 Tool: Git — copies the full project with its history
- 🔗 Install link: https://git-scm.com/downloads
- ⌨️ Command (Linux/macOS/WSL):

```bash
git clone https://github.com/rusu30/fintech-payment-platform.git
cd fintech-payment-platform
ls
```

- ⌨️ Windows PowerShell note: use `dir` instead of `ls`. `cd` works the same.
- 💡 Command meaning: `clone` copies the repository; `cd` enters the folder; `ls`/`dir` lists the files.
- 📺 Expected output: First `Cloning into 'fintech-payment-platform'...`, then a listing that includes `app/`, `docker-compose.yml`, `helm/`, `k8s/`, and `Jenkinsfile`.

![Step 2 screenshot](images/step02-clone.svg)

- ✅ How to know it worked: The folder exists and the listing shows `docker-compose.yml`.
- ❌ Common mistake: Do not clone inside `C:\Windows\system32`; use your Documents folder instead.

## Step 3: Start the app with Docker Compose

- 🎯 Goal: Run the payment app, Postgres, Prometheus, and Grafana together
- 🛠 Tool: Docker Compose — one command starts all four containers defined in `docker-compose.yml`
- 🔗 Install link: https://docs.docker.com/compose/install/ (included with Docker Desktop)
- ⌨️ Command:

```bash
docker compose up --build
```

- 💡 Command meaning: `compose` reads `docker-compose.yml`; `up` starts the services; `--build` builds the app image first.
- 📺 Expected output: The payment-api listens on port 8080, Postgres is healthy, Prometheus is ready on port 9090, and Grafana is available on port 3000.

![Step 3 screenshot](images/step03-compose.svg)

- ✅ How to know it worked: There is no red error loop, and all four services stay up. In a second terminal, `docker compose ps` shows them as running or healthy.
- ❌ Common mistake: If you see "Port already in use", stop the old stack with `docker compose down`, then retry.

## Step 4: Test a payment

- 🎯 Goal: Send one mock payment and confirm the SUCCESS status
- 🛠 Tool: curl — sends an HTTP request from the terminal, like a browser without a screen
- 🔗 Install link: https://curl.se/download.html (built into Windows 10/11, macOS, and Linux)
- ⌨️ Command (Linux/macOS/WSL/Git Bash):

```bash
curl http://localhost:8080/healthz
curl -X POST http://localhost:8080/payments -H "Content-Type: application/json" -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499,"currency":"INR"}'
curl http://localhost:8080/metrics
```

- ⌨️ Windows PowerShell note: PowerShell treats quotes differently and `curl` is an alias for `Invoke-WebRequest`. Use `curl.exe` and escape the inner double quotes:

```powershell
curl.exe http://localhost:8080/healthz
curl.exe -X POST http://localhost:8080/payments -H "Content-Type: application/json" -d '{\"payer\":\"alice@example.com\",\"payee\":\"shop@example.com\",\"amount\":499,\"currency\":\"INR\"}'
```

- 💡 Command meaning: `localhost:8080` is your own computer on port 8080. `-X POST` sends data; `-H` sets the JSON header; `-d` is the data. `/healthz` asks whether the app is alive; `/metrics` returns the metric data that Prometheus reads.
- 📺 Expected output: `{"status":"ok"}`, then a payment with `"status":"SUCCESS"` (real captured output), then the metrics. In the real full run on 22 Dec 2026, payment `pay_d3dea99aa104` succeeded with SUCCESS and Rs 499, the load test succeeded 100/100 times in 1.11s (90.3 requests/second) with p50 16.3ms and p95 60.9ms, the metrics after the load test showed `payments_created_total 101`, and there were 0 errors.

![Step 4 screenshot](images/step04-payment.svg)

- ✅ How to know it worked: The payment status is SUCCESS, and the metrics counter has increased.
- ❌ Common mistake: "Connection refused" means the app is not up. Redo Step 3 and check `docker compose ps`.

## Step 5: Open Grafana and secure it

- 🎯 Goal: Open the dashboard and change the default password immediately
- 🛠 Tool: Grafana — draws graphs from metric data
- 🔗 Install link: https://grafana.com/docs/grafana/latest/setup-grafana/installation/ (here it runs in Docker, no separate install)
- ⌨️ Command:

```text
Browser: http://localhost:3000
```

- 🔒 Security warning: The first login uses the admin account with the password set in `docker-compose.yml` (`GF_SECURITY_ADMIN_PASSWORD`). Default or example passwords are public knowledge. On first login, Grafana asks you to set a new password — do it immediately; use a strong, unique password, and never expose port 3000 to the internet with default credentials. For any shared or cloud deployment, set the password through a secret or an environment variable, and never commit a real password to Git.
- 💡 Meaning: `localhost:3000` is Grafana's address; 3000 is its port.
- 📺 Expected output: The Grafana login screen appears first, followed by the home page after login.

![Step 5 screenshot](images/10-grafana-dashboard.svg)

- ✅ How to know it worked: The dashboard opens (real screenshot from my computer) and the password has been changed from the default.
- ❌ Common mistake: If the page does not open, check `docker compose ps` and confirm that the grafana container is up.

## Step 6: Connect Grafana to Prometheus

- 🎯 Goal: Add Prometheus as a data source
- 🛠 Tool: Grafana + Prometheus — Prometheus stores the metric data and Grafana displays it, so the two must be connected
- 🔗 Install link: https://prometheus.io/download/ (runs in Docker here)
- ⌨️ Command:

```text
Grafana > Connections > Data sources > Add data source > Prometheus
URL: http://prometheus:9090
Save & test
```

- 💡 Meaning: `prometheus:9090` is the container name plus its port, resolved inside the Docker network. `localhost` would point at the Grafana container itself, so it fails.
- 📺 Expected output: A green "Data source is working" message appears (real screenshot).

![Step 6 screenshot](images/06-save-test-green.svg)

- ✅ How to know it worked: A green success message appears when you click Save & test.
- ❌ Common mistake: Do not use `http://localhost:9090` inside Docker; always use `http://prometheus:9090` for container-to-container traffic.

## Step 7: Check Prometheus metrics and alerts

- 🎯 Goal: Query the payment count and see the alert rules
- 🛠 Tool: Prometheus — collects and stores metrics, evaluates alert rules in `observability/prometheus/alerts.yml`
- 🔗 Install link: https://prometheus.io/download/
- ⌨️ Command:

```text
Browser: http://localhost:9090
Query: payments_created_total
```

- 💡 Meaning: 9090 is the Prometheus port. `payments_created_total` is the total payment counter exposed by the app.
- 📺 Expected output: The result shows the number of payments made in Step 4. The repository alert rules are `PaymentApiDown` (critical, the app is unreachable for 1 minute), `PaymentErrorRateHigh` (warning, the 5xx rate stays above the threshold for 2 minutes), and `PaymentLatencyHigh` (warning, p95 latency stays above 1 second for 5 minutes), each linked to a runbook in `docs/runbooks.md`.

![Step 7 screenshot](images/step07-prometheus.svg)

- ✅ How to know it worked: The graph and the number match your payment count.
- ❌ Common mistake: If there is no data, make a payment first (Step 4), then wait about 15 seconds for the next scrape.

## Step 8: Deploy on Kubernetes

- 🎯 Goal: Run the app on a Kubernetes cluster (kind or kubeadm)
- 🛠 Tool: kubectl + Kubernetes — Kubernetes keeps the app running and restarts it if it crashes
- 🔗 Install link: https://kubernetes.io/docs/tasks/tools/
- ⌨️ Command (verified file paths in this repository):

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

- 💡 Command meaning: `apply` creates or updates what the file describes; `-f` names the file. A Namespace is an isolated room; a ConfigMap holds settings; a Deployment runs copies of the app; and a Service provides the stable address.
- 📺 Expected output: The namespace, configmap, deployment, and service are created or configured.

![Step 8 screenshot](images/step08-k8s-apply.svg)

- ✅ How to know it worked: All four commands succeed with no error.
- ❌ Common mistake: Do not apply the whole `k8s/` folder. It also contains `secret.example.yaml` (example only), `hpa.yaml`, and `networkpolicy.yaml`. Apply only the four files above unless you deliberately want the extras, and never commit or apply example secrets as real ones. The deployment reads `DATABASE_URL` from a secret named `payment-api-secrets` that is marked optional, so it starts without it for the demo.

## Step 9: Check that the pods are running

- 🎯 Goal: Verify that two pods are in the Running state
- 🛠 Tool: kubectl — checks the pods; a pod is one running copy of the app
- 🔗 Install link: https://kubernetes.io/docs/tasks/tools/
- ⌨️ Command:

```bash
kubectl get pods -n fintech
kubectl get svc,endpoints -n fintech
```

- 💡 Command meaning: `get pods` lists pods, `-n fintech` selects the fintech namespace. The second command checks the Service and its endpoints, which prove traffic can reach the pods.
- 📺 Expected output: Two pods show READY 1/1 and STATUS Running (real screenshot from my computer), and the endpoints list the pod IPs.

![Step 9 screenshot](images/11-kubernetes-pods-running.svg)

- ✅ How to know it worked: Both pods show READY 1/1 and STATUS Running.
- ❌ Common mistake: If a pod is in CrashLoopBackOff, read the reason with `kubectl logs <pod> -n fintech --previous` and `kubectl describe pod <pod> -n fintech`.

## Step 10: Helm chart check

- 🎯 Goal: Validate the Helm chart before deploying with it
- 🛠 Tool: Helm — package manager for Kubernetes; one chart is the full setup with values
- 🔗 Install link: https://helm.sh/docs/intro/install/
- ⌨️ Command (verified chart path):

```bash
helm lint helm/fintech-payment
helm template helm/fintech-payment
```

- 💡 Command meaning: `lint` checks the chart for errors. `template` prints the final YAML without deploying, so you can review exactly what would be created.
- 📺 Expected output: `1 chart(s) linted, 0 chart(s) failed` (real captured output).

![Step 10 screenshot](images/step10-helm.svg)

- ✅ How to know it worked: There are zero failed charts, and the rendered YAML shows the expected Deployment, Service, and HPA.
- ❌ Common mistake: If lint fails, read the line number in the error and fix that line.

## Step 11: Run tests

- 🎯 Goal: Prove the code works with automated tests
- 🛠 Tool: Python unittest — tests the payment, health, and metrics behaviour automatically
- 🔗 Install link: https://www.python.org/downloads/
- ⌨️ Command (verified test path in this repository):

```bash
python3 -m unittest discover -s app/tests -v
```

- 💡 Command meaning: `-m` runs a module; `discover` finds the tests; `-s app/tests` is the start folder; `-v` prints each test name and result.
- 📺 Expected output: `Ran 5 tests` and `OK` (real captured output).

![Step 11 screenshot](images/step11-tests.svg)

- ✅ How to know it worked: All tests pass and the result is OK.
- ❌ Common mistake: Using the wrong folder is a common mistake: the tests live in `app/tests`, not in a top-level `tests` folder.

## Step 12: CI on GitHub Actions

- 🎯 Goal: Every push builds, tests, and scans automatically
- 🛠 Tool: GitHub Actions + Trivy — CI catches mistakes before deployment; Trivy scans the image for known vulnerabilities
- 🔗 Install link: https://docs.github.com/en/actions (no install; runs on GitHub, workflow file `.github/workflows/ci.yml`)
- ⌨️ Command:

```bash
git add .
git commit -m "describe the change"
git push
```

- 💡 Command meaning: `add` stages the files; `commit` saves a snapshot with a message; `push` sends it to GitHub, which triggers the workflow. Then open the Actions tab.
- 📺 Expected output: A green check on the Actions tab means that the build, test, and scan passed.

![Step 12 screenshot](images/step12-ci.svg)

- ✅ How to know it worked: A green check appears for the latest commit.
- ❌ Common mistake: If you see a red cross, open the failed job log and read the last error lines first.

## Step 13: Jenkins pipeline

- 🎯 Goal: Run the same quality gates on a Jenkins server
- 🛠 Tool: Jenkins — the repository `Jenkinsfile` defines the pipeline, and it is verified as present in this repository
- 🔗 Install link: https://www.jenkins.io/download/
- ⌨️ Command:

```text
Jenkins > New Item > Pipeline > Pipeline script from SCM
Repository: https://github.com/rusu30/fintech-payment-platform.git
Script Path: Jenkinsfile
Build Now
```

- 💡 Meaning: Jenkins reads the `Jenkinsfile` from Git. Stages: Test (`python3 -m unittest discover -s app/tests -v`), Build image (`docker build`), Security scan (Trivy, fails the build on HIGH/CRITICAL findings), Push image (only when `REGISTRY_URL` and registry credentials are configured, so a free local Jenkins stays green), and GitOps handoff (bump `image.tag` in Git so Argo CD deploys).
- 📺 Expected output: In the real stage run on 22 Dec 2026 (with no Jenkins server or Docker on the test VM), the Test stage passed 5 tests, py_compile passed, and the Trivy filesystem scan was clean for HIGH/CRITICAL findings (no findings). The Docker build and registry push still need a Jenkins agent with Docker.

![Step 13 screenshot](images/step17-jenkins.svg)

- ✅ How to know it worked: The pipeline finishes successfully and the Trivy stage has actually run.
- ❌ Common mistake: Docker or Trivy is missing on the Jenkins agent. Install both on the agent, or run Jenkins with Docker access.

## Step 14: Argo CD GitOps

- 🎯 Goal: Deploy Git changes to Kubernetes automatically
- 🛠 Tool: Argo CD — watches Git and keeps the cluster matching it, with prune and self-heal enabled in this repository
- 🔗 Install link: https://argo-cd.readthedocs.io/en/stable/getting_started/
- ⌨️ Command (verified file path):

```bash
kubectl apply -f argocd/application.yaml
```

- 💡 Command meaning: `argocd/application.yaml` tells Argo CD which repository and path to deploy (`helm/fintech-payment`) and into which namespace (`fintech`). Automated sync with prune and self-heal is enabled, and the namespace is created if missing.
- 📺 Expected output: The Argo CD UI shows the application as Synced and Healthy.

![Step 14 screenshot](images/step13-argocd.svg)

- ✅ How to know it worked: The application is Synced and Healthy, with both indicators green.
- ❌ Common mistake: If the application is OutOfSync or Degraded, open it in the UI, read the sync error, and check the Helm values first.

## Step 15: Logs with Kibana and Filebeat

- 🎯 Goal: Make application logs searchable
- 🛠 Tool: Filebeat + Elasticsearch + Kibana — the app already writes one JSON object per log line; the verified config `observability/kibana/filebeat.yml` ships container logs, decodes the JSON into `payment.*` fields, and sends them to Elasticsearch for Kibana
- 🔗 Install links: https://www.elastic.co/guide/en/kibana/current/install.html | https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-installation.html
- ⌨️ Command:

```bash
cat observability/kibana/filebeat.yml
```

- 💡 Command meaning: This prints the shipping config so you can review input paths, JSON decoding, and output hosts before running it.
- 📺 Expected output: The config shows a container input for `*payment-api*.log`, an Elasticsearch output at `http://elasticsearch:9200`, and a Kibana setup at `http://kibana:5601`. Honest note: Elasticsearch and Kibana are not part of `docker-compose.yml` in this repository; you run your own ELK stack and adjust the hosts. The config is real; the stack is bring-your-own.

![Step 15 screenshot](images/step18-kibana.svg)

- ✅ How to know it worked: Filebeat connects, and payment log lines appear in Kibana Discover under the `payment.*` fields.
- ❌ Common mistake: Expecting Kibana to come from Compose is a mistake. It is not included there; start ELK separately or use `kubectl logs` and Grafana for the local demo.

## Step 16: Terraform validate and plan (no spend)

- 🎯 Goal: Preview infrastructure from code without creating paid resources
- 🛠 Tool: Terraform — infrastructure from code files; in this repository `terraform/` uses the Kubernetes provider against your local kubeconfig, so the default creates only a local namespace and resource quota. `terraform/aws.tf.example` is a sketch for EKS when a client budget exists.
- 🔗 Install link: https://developer.hashicorp.com/terraform/install
- ⌨️ Command (verified directory):

```bash
cd terraform
terraform init
terraform validate
terraform plan
cd ..
```

- 💡 Command meaning: `init` downloads the providers; `validate` checks the syntax with no cluster or cloud needed; `plan` shows exactly what would be created. `apply` is the command that creates resources — do not run it unless you mean to.
- 📺 Expected output: In the real run on 22 Dec 2026, init and validate passed, and the plan showed 2 to add (namespace and resource quota), 0 to change, and 0 to destroy. Nothing was applied and no money was spent.

![Step 16 screenshot](images/step14-terraform.svg)

- ✅ How to know it worked: Validate passes and the plan contains no paid cloud resources.
- ❌ Common mistake: Running `apply` against a cloud account by accident is a risk. Always read the plan first; the default in this repository is local-only by design.

## Step 17: Ansible server setup

- 🎯 Goal: Prepare a fresh Linux server repeatably
- 🛠 Tool: Ansible — runs setup tasks from a playbook over SSH; the verified files are `ansible/site.yml` and `ansible/inventory.example.ini`, and `ansible/requirements.yml` lists the one collection it needs
- 🔗 Install link: https://docs.ansible.com/ansible/latest/installation_guide/ (Linux/WSL; `pip install ansible` works)
- ⌨️ Command:

```bash
# One-time: install the collection this playbook needs (firewall module)
ansible-galaxy collection install -r ansible/requirements.yml
cp ansible/inventory.example.ini ansible/inventory.ini
# Edit ansible/inventory.ini: set your server IP and SSH user. Never commit real keys.
# Check first, change nothing:
ansible-playbook -i ansible/inventory.ini ansible/site.yml --syntax-check
# Then run for real:
ansible-playbook -i ansible/inventory.ini ansible/site.yml
```

- 💡 Command meaning: The inventory lists the target servers, and the playbook lists the tasks: updating packages, installing base tools, Docker, and kubectl, and configuring the firewall for SSH, HTTP, and HTTPS. Running it twice should report no changes the second time; that property is called idempotence.
- 📺 Expected output: A real check on 22 Dec 2026 caught this live: without the collection, the syntax check stops with `couldn't resolve module/action 'community.general.ufw'` at `site.yml:30`. That is why the install command is now the first line above, and `requirements.yml` is part of the publish pack. The playbook YAML itself parses cleanly, with 7 tasks, 1 handler, and 2 firewall tasks. A full server run still needs a real Ubuntu server and was not run here.

![Step 17 screenshot](images/step15-ansible.svg)

- ✅ How to know it worked: The result shows `failed=0`, and the server has Docker and kubectl.
- ❌ Common mistake: Skipping the collection install leads to the `community.general.ufw` error above. Another mistake is committing `inventory.ini` with a real server address or keys; keep the example in Git and the real inventory out of Git.

## Step 18: Production settings already in this repository

- 🎯 Goal: Know what protects the app in production and where each value lives
- 🛠 Tool: Kubernetes Deployment and Helm values — the verified real values are listed below
- ⌨️ Command:

```bash
grep -A 20 "resources:" k8s/deployment.yaml
kubectl get hpa -n fintech
```

- 💡 Meaning and real values: The resource requests are CPU `100m` and memory `128Mi` (the guaranteed scheduling baseline); the limits are CPU `500m` and memory `256Mi` (the hard ceiling; exceeding the memory limit means OOMKilled, exit code 137). The liveness probe checks `/healthz` every 10 seconds after a 5-second delay and restarts a dead container. The readiness probe checks `/readyz` every 5 seconds after a 3-second delay and removes an unready pod from the Service endpoints without restarting it. The security context runs the container as non-root, blocks privilege escalation, and drops all Linux capabilities. The Helm values enable autoscaling from 2 to 6 replicas with a 70 percent CPU target. The Prometheus scrape annotations are on the pod template, and the alert rules live in `observability/prometheus/alerts.yml`.
- 📺 Expected output: The resource and probe blocks print exactly as shown above, and the HPA shows the current and target CPU.

![Step 18 screenshot](images/step19-production.svg)

- ✅ How to know it worked: You can point to each value in `k8s/deployment.yaml` or `helm/fintech-payment/values.yaml`.
- ❌ Common mistake: Setting limits equal to requests everywhere without measuring usage first is a mistake. Measure the real usage in Grafana first, then tune.

## Step 19: Rollback a bad deploy

- 🎯 Goal: Return to the previous working version fast
- 🛠 Tool: kubectl rollout — Kubernetes keeps deployment revision history
- ⌨️ Command:

```bash
kubectl rollout history deployment/payment-api -n fintech
kubectl rollout undo deployment/payment-api -n fintech
kubectl rollout status deployment/payment-api -n fintech
```

- 💡 Command meaning: `history` lists the revisions; `undo` returns to the previous revision; `status` waits until the rollback finishes. With Argo CD automated sync and self-heal enabled, also revert the bad commit in Git; otherwise, Argo CD will re-apply it.
- 📺 Expected output: The output shows `deployment.apps/payment-api rolled back`, followed by `successfully rolled out`.

![Step 19 screenshot](images/step20-rollback.svg)

- ✅ How to know it worked: The pods return to the Running state on the old image, and `/healthz` answers again.
- ❌ Common mistake: Rolling back in the cluster but not in Git while GitOps self-heal is on is a mistake. Fix the Git repository too.

## Step 20: Stop everything

- 🎯 Goal: Clean up containers and the namespace
- 🛠 Tool: Docker Compose and kubectl — cleanup frees memory and ports
- ⌨️ Command:

```bash
docker compose down
kubectl delete namespace fintech
```

- 💡 Command meaning: `down` stops and removes Compose containers and networks. Deleting the namespace removes everything inside it. Add `-v` to `docker compose down` only if you also want the Postgres volume data deleted.
- 📺 Expected output: The containers are removed and the namespace is deleted.

![Step 20 screenshot](images/step16-down.svg)

- ✅ How to know it worked: `docker compose ps` is empty and `kubectl get pods -n fintech` reports that the namespace is gone.
- ❌ Common mistake: Using `down -v` casually can delete local data that you wanted to keep.

## Troubleshooting Table

| Symptom | First checks | Diagnose commands | Likely fix |
|---|---|---|---|
| CrashLoopBackOff | The app crashes on start; read the previous logs | `kubectl logs <pod> -n fintech --previous` and `kubectl describe pod <pod> -n fintech` | Fix the config, environment, or code, then redeploy; check the ConfigMap values |
| OOMKilled, exit code 137 | The memory limit is too low for the real usage | `kubectl describe pod <pod> -n fintech` (Last State) and `kubectl top pods -n fintech` | Raise the memory limit in the deployment or values after checking the usage in Grafana |
| ImagePullBackOff | The image name or tag is wrong, or the registry is private | `kubectl describe pod <pod> -n fintech` (Events) | Fix the image name or tag; for local kind, load the image into the cluster; add a registry pull secret if the registry is private |
| Pod Pending | There is no node capacity, or the requests cannot be scheduled | `kubectl describe pod <pod> -n fintech` and `kubectl get nodes` | Lower the requests, free up capacity, or add a node; check the taints and node selectors |
| Service has no endpoints | The selector labels do not match the pod labels, or the pods are not Ready | `kubectl get endpoints -n fintech` and `kubectl get pods -n fintech --show-labels` | Match the Service selector to the pod labels and fix any readiness probe failures |
| Grafana shows no data | The data source URL or scrape target is wrong | Grafana data source Save & test; Prometheus Targets page at `http://localhost:9090/targets` | Use `http://prometheus:9090` inside Docker; confirm payment-api target is UP |
| Payment returns 5xx | An app error or a dependency is down | `curl http://localhost:8080/healthz`, `docker compose logs payment-api`, alert `PaymentErrorRateHigh` | Read the JSON logs, check the Postgres health, and follow `docs/runbooks.md` |

## Honest Notes

- The payment flow is a mock: the records are kept in memory; Postgres in Compose shows where real records would live; and no real money moves.
- Elasticsearch/Kibana are configuration-only in this repository; the ELK stack itself is bring-your-own.
- The Terraform default targets local Kubernetes only; the AWS file is an example sketch, not an applied cloud setup.
- The Jenkins push stage is intentionally guarded so that a free local Jenkins stays green without a registry.

## Full run verification (22 Dec 2026)

The following were actually run and captured in `run-outputs/`: the app and a payment with SUCCESS status, the load test at 100/100 and 90.3 req/s, the tests at 5/5 OK, Helm lint and template OK, kubeconform with 6/6 k8s resources valid and the Helm render 3/3 valid, the Terraform plan with 2 to add (no apply), the Jenkins test, compile, and Trivy stages clean, and the Filebeat YAML parsing OK.

Honest gaps: there was no Docker or Jenkins server, Argo CD sync, ELK stack, or Ansible server run on the test VM; the application's data store is in-memory, so database backup and restore are not possible yet (Postgres in Compose is wiring only). Every step above has its screenshot embedded in that step.
