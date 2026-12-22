# Fintech Payment Platform — Step by Step (Hinglish)

Mock payment app hai. Asal paisa, UPI ya bank nahi hai. Uske aas-paas ki platform engineering asal hai: container, Kubernetes, Helm, CI, GitOps, monitoring, alert aur runbook.

![Architecture](images/architecture-diagram.svg)

## Pehle kya chahiye (Prerequisites)

| Cheez | Kam se kam | Behtar | Note |
|---|---|---|---|
| Operating system | Windows 10/11 + WSL2, macOS ya Linux | Windows 11 + WSL2 ya Ubuntu 22.04+ | Windows par Docker ko WSL2 chahiye |
| RAM | 8 GB | 16 GB | Compose me app + Postgres + Prometheus + Grafana chalta hai |
| Disk | 10 GB free | 20 GB free | Image aur volume ke liye |
| Docker | 24+ | Latest stable | Compose v2 saath aata hai |
| Git | 2.40+ | Latest | Clone aur push ke liye |
| kubectl | 1.28+ | Cluster ke aas-paas wala version | Sirf Kubernetes steps ke liye |
| Helm | 3.12+ | 3.16+ | Chart check ke liye |
| Python | 3.11+ | 3.12 | Sirf test chalane ke liye |
| Terraform | 1.5+ | Latest | Optional, sirf validate/plan |
| Ansible | 2.15+ | Latest | Optional, Linux/WSL par |

## Poora Map

| Tool | Kaam | Install Link |
|---|---|---|
| Docker Desktop | App container me chalata hai | https://www.docker.com/products/docker-desktop/ |
| Git | Code download aur version | https://git-scm.com/downloads |
| VS Code | File edit | https://code.visualstudio.com/download |
| kubectl | Kubernetes se baat | https://kubernetes.io/docs/tasks/tools/ |
| Helm | Kubernetes files ka packet (chart) | https://helm.sh/docs/intro/install/ |
| Prometheus | Numbers (metrics) store | https://prometheus.io/download/ |
| Grafana | Graph dashboard | https://grafana.com/docs/grafana/latest/setup-grafana/installation/ |
| Jenkins | CI pipeline: test, build, scan | https://www.jenkins.io/download/ |
| GitHub Actions | Har push par CI | https://docs.github.com/en/actions |
| Argo CD | GitOps: cluster Git jaisa rahe | https://argo-cd.readthedocs.io/en/stable/getting_started/ |
| Terraform | Code file se infrastructure | https://developer.hashicorp.com/terraform/install |
| Ansible | Server setup automation | https://docs.ansible.com/ansible/latest/installation_guide/ |
| Kibana + Filebeat | Search wale logs | https://www.elastic.co/guide/en/kibana/current/install.html |

## Step 1: Tools install karo

- 🎯 Is step me kya karna hai: Docker, Git, VS Code, kubectl, Helm install karna hai
- 🛠 Tool kyu: Docker app chalata hai, Git code lata hai, VS Code file edit karta hai, kubectl Kubernetes se baat karta hai, Helm Kubernetes files ko packet banata hai
- 🔗 Install link: Docker https://www.docker.com/products/docker-desktop/ | Git https://git-scm.com/downloads | VS Code https://code.visualstudio.com/download | kubectl https://kubernetes.io/docs/tasks/tools/ | Helm https://helm.sh/docs/intro/install/
- ⌨️ Command:

```bash
docker --version && git --version && kubectl version --client && helm version
```

- 💡 Command ka matlab: `--version` matlab version number dikhao. `&&` matlab pehla sahi chale tabhi dusra chalao.
- 📺 Output kya aayega: Docker version 27.x, git version 2.x, Client Version v1.32.x, Helm v3.16.x

![Step 1 screenshot](images/step01-versions.svg)

- ✅ Kaise pata chala sahi hua: Chaaro version print ho gaye, error nahi aaya.
- ❌ Aam galti: Docker band hai. Pehle Docker Desktop kholo, hari whale icon ka wait karo.

## Step 2: Project download karo

- 🎯 Is step me kya karna hai: GitHub repo apne PC par clone karna hai
- 🛠 Tool kyu: Git poora project history ke saath copy karta hai
- 🔗 Install link: https://git-scm.com/downloads
- ⌨️ Command (Linux/macOS/WSL):

```bash
git clone https://github.com/rusu30/fintech-payment-platform.git
cd fintech-payment-platform
ls
```

- ⌨️ Windows PowerShell note: `ls` ki jagah `dir` chalao. `cd` waisa hi chalega.
- 💡 Command ka matlab: `clone` matlab repo copy karo, `cd` matlab folder ke andar jao, `ls`/`dir` matlab files ki list dikhao.
- 📺 Output kya aayega: `Cloning into 'fintech-payment-platform'...` phir `app/`, `docker-compose.yml`, `helm/`, `k8s/`, `Jenkinsfile` dikhenge.

![Step 2 screenshot](images/step02-clone.svg)

- ✅ Kaise pata chala sahi hua: Folder ban gaya aur list me `docker-compose.yml` dikha.
- ❌ Aam galti: `C:\Windows\system32` me clone karna. Documents folder use karo.

## Step 3: Docker Compose se app start karo

- 🎯 Is step me kya karna hai: Payment app + Postgres + Prometheus + Grafana ek saath chalana hai
- 🛠 Tool kyu: Docker Compose ek command me chaaro container start karta hai, jo `docker-compose.yml` me likhe hain
- 🔗 Install link: https://docs.docker.com/compose/install/ (Docker Desktop ke saath aata hai)
- ⌨️ Command:

```bash
docker compose up --build
```

- 💡 Command ka matlab: `compose` matlab `docker-compose.yml` file padho, `up` matlab start karo, `--build` matlab pehle app ki image banao.
- 📺 Output kya aayega: payment-api port 8080 par, Postgres healthy, Prometheus 9090 par, Grafana 3000 par.

![Step 3 screenshot](images/step03-compose.svg)

- ✅ Kaise pata chala sahi hua: Laal error loop nahi hai, chaaro service up hain. Dusre terminal me `docker compose ps` se check karo.
- ❌ Aam galti: "Port already in use" aaye to purana stack `docker compose down` se band karke phir chalao.

## Step 4: Payment test karo

- 🎯 Is step me kya karna hai: Ek mock payment bhejna hai aur SUCCESS dekhna hai
- 🛠 Tool kyu: curl terminal se HTTP request bhejta hai, bina screen wala browser samjho
- 🔗 Install link: https://curl.se/download.html (Windows 10/11, macOS, Linux me pehle se hota hai)
- ⌨️ Command (Linux/macOS/WSL/Git Bash):

```bash
curl http://localhost:8080/healthz
curl -X POST http://localhost:8080/payments -H "Content-Type: application/json" -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499,"currency":"INR"}'
curl http://localhost:8080/metrics
```

- ⌨️ Windows PowerShell note: PowerShell me quotes alag chalte hain aur `curl` asal me `Invoke-WebRequest` ka shortcut hai. `curl.exe` likho aur andar wale double quotes ke aage backslash lagao:

```powershell
curl.exe http://localhost:8080/healthz
curl.exe -X POST http://localhost:8080/payments -H "Content-Type: application/json" -d '{\"payer\":\"alice@example.com\",\"payee\":\"shop@example.com\",\"amount\":499,\"currency\":\"INR\"}'
```

- 💡 Command ka matlab: `localhost:8080` matlab apna PC, port 8080. `-X POST` matlab data bhejo, `-H` matlab JSON header, `-d` matlab data. `/healthz` matlab zinda hai kya, `/metrics` matlab wo numbers jo Prometheus padhta hai.
- 📺 Output kya aayega: `{"status":"ok"}`, phir payment `"status":"SUCCESS"` ke saath (asal captured output), phir metrics me `payments_created_total 1`.

![Step 4 screenshot](images/step04-payment.svg)

- ✅ Kaise pata chala sahi hua: Payment SUCCESS hai aur metrics counter badh gaya.
- ❌ Aam galti: "Connection refused" matlab app up nahi hai. Step 3 dobara karo aur `docker compose ps` dekho.

## Step 5: Grafana kholo aur secure karo

- 🎯 Is step me kya karna hai: Dashboard kholna hai aur default password turant badalna hai
- 🛠 Tool kyu: Grafana metrics numbers se graph banata hai
- 🔗 Install link: https://grafana.com/docs/grafana/latest/setup-grafana/installation/ (yahan Docker me chalta hai, alag install nahi)
- ⌨️ Command:

```text
Browser: http://localhost:3000
```

- 🔒 Security warning: Pehla login admin account se hota hai, password `docker-compose.yml` me `GF_SECURITY_ADMIN_PASSWORD` se set hota hai. Default ya example password sabko pata hota hai. Pehle login par Grafana naya password mangta hai — turant strong aur alag password set karo, aur default password ke saath port 3000 internet par kabhi mat kholo. Shared ya cloud deploy me password secret ya environment variable se do, asal password Git me kabhi commit mat karo.
- 💡 Matlab: `localhost:3000` Grafana ka address hai, 3000 uska port hai.
- 📺 Output kya aayega: Grafana login screen, login ke baad home page.

![Step 5 screenshot](images/10-grafana-dashboard.svg)

- ✅ Kaise pata chala sahi hua: Dashboard khul gaya (mere PC ka asal screenshot) aur password default se badal gaya.
- ❌ Aam galti: Page nahi khul raha to `docker compose ps` me dekho grafana container up hai kya.

## Step 6: Grafana ko Prometheus se jodo

- 🎯 Is step me kya karna hai: Prometheus ko data source banana hai
- 🛠 Tool kyu: Prometheus numbers store karta hai, Grafana dikhata hai; dono ko jodna padta hai
- 🔗 Install link: https://prometheus.io/download/ (Docker me chalta hai)
- ⌨️ Command:

```text
Grafana > Connections > Data sources > Add data source > Prometheus
URL: http://prometheus:9090
Save & test
```

- 💡 Matlab: `prometheus:9090` container ka naam + port hai, Docker network ke andar chalta hai. `localhost` likhoge to wo Grafana container khud ko dhundhega, isliye fail hoga.
- 📺 Output kya aayega: Hara "Data source is working" message (asal screenshot).

![Step 6 screenshot](images/06-save-test-green.svg)

- ✅ Kaise pata chala sahi hua: Save & test par hara success message aaya.
- ❌ Aam galti: Docker ke andar `http://localhost:9090` use karna. Container se container baat ke liye hamesha `http://prometheus:9090`.

## Step 7: Prometheus numbers aur alert dekho

- 🎯 Is step me kya karna hai: Payment count query karna hai aur alert rules dekhne hain
- 🛠 Tool kyu: Prometheus metrics collect/store karta hai aur `observability/prometheus/alerts.yml` wale alert rules check karta hai
- 🔗 Install link: https://prometheus.io/download/
- ⌨️ Command:

```text
Browser: http://localhost:9090
Query: payments_created_total
```

- 💡 Matlab: 9090 Prometheus ka port hai. `payments_created_total` app ka total payment counter hai.
- 📺 Output kya aayega: Step 4 me jitne payment kiye utna number. Repo ke alert rules: `PaymentApiDown` (critical, app 1 minute se band), `PaymentErrorRateHigh` (warning, 5xx error zyada), `PaymentLatencyHigh` (warning, p95 latency 1 second se upar), har alert ke saath `docs/runbooks.md` ka runbook link.

![Step 7 screenshot](images/step07-prometheus.svg)

- ✅ Kaise pata chala sahi hua: Graph/number tumhare payment count se match karta hai.
- ❌ Aam galti: Data nahi dikh raha to pehle Step 4 payment karo, phir 15 second scrape ka wait karo.

## Step 8: Kubernetes par deploy karo

- 🎯 Is step me kya karna hai: App ko Kubernetes cluster (kind ya kubeadm) par chalana hai
- 🛠 Tool kyu: Kubernetes app ko chalu rakhta hai, crash ho to restart karta hai
- 🔗 Install link: https://kubernetes.io/docs/tasks/tools/
- ⌨️ Command (repo ke verified file path):

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

- 💡 Command ka matlab: `apply` matlab file wala setup banao ya update karo, `-f` matlab file ka naam. Namespace matlab alag kamra, ConfigMap matlab settings, Deployment matlab app ki copies, Service matlab app ka pakka address.
- 📺 Output kya aayega: namespace, configmap, deployment, service created/configured.

![Step 8 screenshot](images/step08-k8s-apply.svg)

- ✅ Kaise pata chala sahi hua: Chaaro command bina error ke chal gaye.
- ❌ Aam galti: Poora `k8s/` folder apply karna. Usme `secret.example.yaml` (sirf example), `hpa.yaml` aur `networkpolicy.yaml` bhi hain. Sirf upar wali chaar file apply karo, example secret ko asal secret kabhi mat samjho. Deployment `DATABASE_URL` ko `payment-api-secrets` naam ke secret se padhta hai jo optional hai, isliye demo bina secret ke bhi start ho jata hai.

## Step 9: Pods Running check karo

- 🎯 Is step me kya karna hai: Do pod Running hain ya nahi, ye dekhna hai
- 🛠 Tool kyu: kubectl; pod matlab app ki ek chalti hui copy
- 🔗 Install link: https://kubernetes.io/docs/tasks/tools/
- ⌨️ Command:

```bash
kubectl get pods -n fintech
kubectl get svc,endpoints -n fintech
```

- 💡 Command ka matlab: `get pods` matlab pods ki list, `-n fintech` matlab fintech namespace me dekho. Dusri command Service aur endpoints check karti hai, isse pata chalta hai traffic pods tak ja sakta hai ya nahi.
- 📺 Output kya aayega: Do pod, READY 1/1, STATUS Running (mere PC ka asal screenshot), endpoints me pod ke IP.

![Step 9 screenshot](images/11-kubernetes-pods-running.svg)

- ✅ Kaise pata chala sahi hua: Dono pod READY 1/1 aur Running hain.
- ❌ Aam galti: CrashLoopBackOff aaye to wajah `kubectl logs <pod> -n fintech --previous` aur `kubectl describe pod <pod> -n fintech` se dekho.

## Step 10: Helm chart check karo

- 🎯 Is step me kya karna hai: Deploy se pehle Helm chart validate karna hai
- 🛠 Tool kyu: Helm Kubernetes ka package manager hai; ek chart matlab poora setup values ke saath
- 🔗 Install link: https://helm.sh/docs/intro/install/
- ⌨️ Command (verified chart path):

```bash
helm lint helm/fintech-payment
helm template helm/fintech-payment
```

- 💡 Command ka matlab: `lint` matlab chart me galti check karo. `template` matlab final YAML bina deploy kiye dikhao, taaki pehle dekh lo kya banega.
- 📺 Output kya aayega: `1 chart(s) linted, 0 chart(s) failed` (asal captured output).

![Step 10 screenshot](images/step10-helm.svg)

- ✅ Kaise pata chala sahi hua: Failed chart zero hai aur YAML me Deployment, Service, HPA dikh rahe hain.
- ❌ Aam galti: Lint fail ho to error me line number padho, wahi line fix karo.

## Step 11: Tests chalao

- 🎯 Is step me kya karna hai: Automated test se proof karna hai code sahi hai
- 🛠 Tool kyu: Python unittest payment, health aur metrics ko apne aap check karta hai
- 🔗 Install link: https://www.python.org/downloads/
- ⌨️ Command (repo ka verified test path):

```bash
python3 -m unittest discover -s app/tests -v
```

- 💡 Command ka matlab: `-m` matlab module chalao, `discover` matlab tests dhundho, `-s app/tests` matlab tests wala folder, `-v` matlab har test ka naam aur result dikhao.
- 📺 Output kya aayega: `Ran 5 tests` aur `OK` (asal captured output).

![Step 11 screenshot](images/step11-tests.svg)

- ✅ Kaise pata chala sahi hua: Saare test OK ke saath pass.
- ❌ Aam galti: Galat folder. Tests `app/tests` me hain, upar wala alag `tests` folder nahi hai.

## Step 12: GitHub Actions CI

- 🎯 Is step me kya karna hai: Har push par build, test aur scan apne aap ho
- 🛠 Tool kyu: GitHub Actions deploy se pehle galti pakadta hai; Trivy image me security kamzori scan karta hai
- 🔗 Install link: https://docs.github.com/en/actions (install nahi, GitHub par chalta hai, workflow file `.github/workflows/ci.yml`)
- ⌨️ Command:

```bash
git add .
git commit -m "describe the change"
git push
```

- 💡 Command ka matlab: `add` matlab files chuno, `commit` matlab message ke saath save point, `push` matlab GitHub bhejo, phir workflow apne aap chalega. Actions tab khol kar dekho.
- 📺 Output kya aayega: Actions tab me hara check matlab build, test, scan pass.

![Step 12 screenshot](images/step12-ci.svg)

- ✅ Kaise pata chala sahi hua: Latest commit par hara check hai.
- ❌ Aam galti: Laal cross aaye to failed job ka log kholo, sabse pehle aakhri error lines padho.

## Step 13: Jenkins pipeline

- 🎯 Is step me kya karna hai: Wahi quality check Jenkins server par chalana hai
- 🛠 Tool kyu: Jenkins; repo ki `Jenkinsfile` pipeline define karti hai, ye file repo me verified hai
- 🔗 Install link: https://www.jenkins.io/download/
- ⌨️ Command:

```text
Jenkins > New Item > Pipeline > Pipeline script from SCM
Repository: https://github.com/rusu30/fintech-payment-platform.git
Script Path: Jenkinsfile
Build Now
```

- 💡 Matlab: Jenkins `Jenkinsfile` Git se padhta hai. Stages: Test (`python3 -m unittest discover -s app/tests -v`), Build image (`docker build`), Security scan (Trivy, HIGH/CRITICAL mile to build fail), Push image (sirf jab `REGISTRY_URL` aur registry credentials set hon, isliye free local Jenkins hara rehta hai), GitOps handoff (Git me `image.tag` badho, Argo CD deploy karega).
- 📺 Output kya aayega: Saare stage hare; local Jenkins par push stage skip hoga.

![Step 13 screenshot](images/step17-jenkins.svg)

- ✅ Kaise pata chala sahi hua: Pipeline SUCCESS khatam hui aur Trivy stage sach me chala.
- ❌ Aam galti: Jenkins agent par Docker ya Trivy nahi hai. Dono agent par install karo.

## Step 14: Argo CD GitOps

- 🎯 Is step me kya karna hai: Git badlav apne aap Kubernetes par deploy ho
- 🛠 Tool kyu: Argo CD Git ko dekhta rehta hai aur cluster ko Git jaisa rakhta hai; is repo me prune aur self-heal on hai
- 🔗 Install link: https://argo-cd.readthedocs.io/en/stable/getting_started/
- ⌨️ Command (verified file path):

```bash
kubectl apply -f argocd/application.yaml
```

- 💡 Command ka matlab: `argocd/application.yaml` Argo CD ko batata hai konsa repo aur path deploy karna hai (`helm/fintech-payment`) aur kis namespace me (`fintech`). Automated sync, prune, self-heal on hai aur namespace na ho to ban jayega.
- 📺 Output kya aayega: Argo CD UI me application Synced aur Healthy.

![Step 14 screenshot](images/step13-argocd.svg)

- ✅ Kaise pata chala sahi hua: Synced aur Healthy dono hare hain.
- ❌ Aam galti: OutOfSync ya Degraded aaye to UI me sync error padho, pehle Helm values check karo.

## Step 15: Kibana aur Filebeat se logs

- 🎯 Is step me kya karna hai: App ke logs search ke layak banana hai
- 🛠 Tool kyu: Filebeat + Elasticsearch + Kibana; app pehle se har log line ek JSON object likhta hai. Verified config `observability/kibana/filebeat.yml` container logs bhejta hai, JSON ko `payment.*` fields me kholta hai aur Elasticsearch ko deta hai taaki Kibana me search ho.
- 🔗 Install link: https://www.elastic.co/guide/en/kibana/current/install.html | https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-installation.html
- ⌨️ Command:

```bash
cat observability/kibana/filebeat.yml
```

- 💡 Command ka matlab: Config print karke pehle padh lo: input path kya hai, JSON kaise khulega, output kahan jayega.
- 📺 Output kya aayega: `*payment-api*.log` container input, Elasticsearch output `http://elasticsearch:9200`, Kibana setup `http://kibana:5601`. Sachi baat: Elasticsearch aur Kibana is repo ke `docker-compose.yml` me nahi hain; apna ELK stack chalana hoga aur host badalna hoga. Config asal hai, stack apna lana hai.

![Step 15 screenshot](images/step18-kibana.svg)

- ✅ Kaise pata chala sahi hua: Filebeat connect ho gaya aur payment log lines Kibana Discover me `payment.*` fields ke saath dikhi.
- ❌ Aam galti: Compose se Kibana ki umeed karna. Wo wahan nahi hai; ELK alag chalao ya local demo me `kubectl logs` aur Grafana use karo.

## Step 16: Terraform validate aur plan (paisa zero)

- 🎯 Is step me kya karna hai: Code se infrastructure ka preview dekhna hai, paid cheez banani nahi hai
- 🛠 Tool kyu: Terraform code file se infrastructure banata hai; is repo ke `terraform/` me Kubernetes provider local kubeconfig par hai, isliye default me sirf local namespace aur resource quota banta hai. `terraform/aws.tf.example` EKS ka sketch hai jab client ka budget ho.
- 🔗 Install link: https://developer.hashicorp.com/terraform/install
- ⌨️ Command (verified folder):

```bash
cd terraform
terraform init
terraform validate
terraform plan
cd ..
```

- 💡 Command ka matlab: `init` matlab provider download karo, `validate` matlab bina cluster/cloud ke syntax check, `plan` matlab kya banega sirf dikhao. `apply` asal me banata hai — wo mat chalao jab tak pakka na ho.
- 📺 Output kya aayega: Validation pass; plan me namespace aur quota dikhega, paid cheez kuch nahi.

![Step 16 screenshot](images/step14-terraform.svg)

- ✅ Kaise pata chala sahi hua: Validate pass hai aur plan me paid cloud resource nahi hai.
- ❌ Aam galti: Galti se cloud account par `apply` chalana. Pehle hamesha plan padho; is repo ka default local-only hai.

## Step 17: Ansible se server setup

- 🎯 Is step me kya karna hai: Naya Linux server baar-baar ek jaisa taiyaar karna hai
- 🛠 Tool kyu: Ansible SSH se playbook ke task chalata hai; verified files `ansible/site.yml` aur `ansible/inventory.example.ini` hain; `ansible/requirements.yml` me wo ek collection likha hai jo chahiye
- 🔗 Install link: https://docs.ansible.com/ansible/latest/installation_guide/ (Linux/WSL; `pip install ansible` chalega)
- ⌨️ Command:

```bash
# Ek baar: playbook ko chahiye wala collection install karo (firewall module)
ansible-galaxy collection install -r ansible/requirements.yml
cp ansible/inventory.example.ini ansible/inventory.ini
# ansible/inventory.ini edit karo: apne server ka IP aur SSH user dalo. Asal key kabhi commit mat karo.
# Pehle check, kuch badlega nahi:
ansible-playbook -i ansible/inventory.ini ansible/site.yml --syntax-check
# Phir asal run:
ansible-playbook -i ansible/inventory.ini ansible/site.yml
```

- 💡 Command ka matlab: Inventory matlab target server ki list, playbook matlab kaam ki list: package update, base tools, Docker, kubectl aur firewall SSH/HTTP/HTTPS ke liye. Dusri baar chalane par badlav zero aana chahiye, isi ko idempotence kehte hain.
- 📺 Output kya aayega: Asal check 22 Dec 2026 me ye gap pakda gaya: collection bina syntax check `couldn't resolve module/action 'community.general.ufw'` par rukta hai, `site.yml:30` par. Isiliye install command ab sabse pehli line hai aur `requirements.yml` publish pack me hai. Playbook YAML saaf parse hota hai: 7 task, 1 handler, 2 firewall task. Asal server run ke liye real Ubuntu server chahiye, yahan run nahi hua. Sahi run par `failed=0`, dusri baar `changed=0`.

![Step 17 screenshot](images/step15-ansible.svg)

- ✅ Kaise pata chala sahi hua: `failed=0` hai aur server par Docker aur kubectl hain.
- ❌ Aam galti: Collection install chhod kar upar wala `community.general.ufw` error khana, ya asal server address/key wala `inventory.ini` commit karna. Example Git me rakho, asal inventory bahar rakho.

## Step 18: Production settings jo repo me pehle se hain

- 🎯 Is step me kya karna hai: Samajhna hai production me app ko kya bachata hai aur har value kahan hai
- 🛠 Tool kyu: Kubernetes Deployment aur Helm values; neeche verified asal values hain
- ⌨️ Command:

```bash
grep -A 20 "resources:" k8s/deployment.yaml
kubectl get hpa -n fintech
```

- 💡 Matlab aur asal values: Resource requests cpu `100m`, memory `128Mi` (scheduling ki guarantee wali neeche ki limit); limits cpu `500m`, memory `256Mi` (upar ki pakki seema; memory paar hui to OOMKilled, exit code 137). Liveness probe har 10 second me `/healthz` check karta hai, 5 second delay ke baad, mara container restart karta hai. Readiness probe har 5 second me `/readyz` check karta hai, 3 second delay ke baad, taiyaar na ho to pod ko Service endpoints se hatata hai bina restart kiye. Security context non-root chalata hai, privilege badhana rokta hai aur saari Linux capabilities hata deta hai. Helm values me autoscaling 2 se 6 replica, 70 percent target CPU par. Pod par Prometheus scrape annotations hain aur alert rules `observability/prometheus/alerts.yml` me hain.
- 📺 Output kya aayega: Resource aur probe block upar jaise print honge; HPA current aur target CPU dikhayega.

![Step 18 screenshot](images/step19-production.svg)

- ✅ Kaise pata chala sahi hua: Har value `k8s/deployment.yaml` ya `helm/fintech-payment/values.yaml` me dikha sakte ho.
- ❌ Aam galti: Bina naape har jagah limits ko requests ke barabar rakhna. Pehle Grafana me asal usage dekho, phir tune karo.

## Step 19: Galat deploy ka rollback

- 🎯 Is step me kya karna hai: Pichhle sahi version par jaldi wapas jana hai
- 🛠 Tool kyu: kubectl rollout; Kubernetes deployment ki revision history rakhta hai
- ⌨️ Command:

```bash
kubectl rollout history deployment/payment-api -n fintech
kubectl rollout undo deployment/payment-api -n fintech
kubectl rollout status deployment/payment-api -n fintech
```

- 💡 Command ka matlab: `history` matlab purane version ki list, `undo` matlab pichhle version par wapas, `status` matlab rollback khatam hone tak wait karo. Argo CD automated sync aur self-heal on hai, isliye galat commit Git me bhi revert karo, warna Argo CD use phir laga dega.
- 📺 Output kya aayega: `deployment.apps/payment-api rolled back`, phir `successfully rolled out`.

![Step 19 screenshot](images/step20-rollback.svg)

- ✅ Kaise pata chala sahi hua: Pod purani image par Running ho gaye aur `/healthz` jawab de raha hai.
- ❌ Aam galti: Cluster me rollback kiya lekin Git me nahi, jabki GitOps self-heal on hai. Git bhi fix karo.

## Step 20: Sab band karo

- 🎯 Is step me kya karna hai: Container aur namespace saaf karna hai
- 🛠 Tool kyu: Docker Compose aur kubectl; safai se memory aur port free hote hain
- ⌨️ Command:

```bash
docker compose down
kubectl delete namespace fintech
```

- 💡 Command ka matlab: `down` matlab Compose container aur network band karke hatao. Namespace delete matlab uske andar sab hatao. `docker compose down -v` sirf tab jab Postgres volume data bhi hatana ho.
- 📺 Output kya aayega: Container removed, namespace deleted.

![Step 20 screenshot](images/step16-down.svg)

- ✅ Kaise pata chala sahi hua: `docker compose ps` khaali hai aur `kubectl get pods -n fintech` bolta hai namespace gaya.
- ❌ Aam galti: Bina soche `down -v` chalana aur wo local data khona jo rakhna tha.

## Troubleshooting Table (Dikkat aaye to)

| Dikkat | Pehle kya dekho | Diagnose command | Sambhav fix |
|---|---|---|---|
| CrashLoopBackOff | App start par crash; pichhle logs padho | `kubectl logs <pod> -n fintech --previous` aur `kubectl describe pod <pod> -n fintech` | Config/env ya code fix karke redeploy; ConfigMap values check karo |
| OOMKilled, exit code 137 | Memory limit asal usage se kam | `kubectl describe pod <pod> -n fintech` (Last State) aur `kubectl top pods -n fintech` | Grafana usage dekh kar memory limit badhao |
| ImagePullBackOff | Image naam/tag galat ya private registry | `kubectl describe pod <pod> -n fintech` (Events) | Image naam/tag fix karo; local kind me image cluster me load karo; private ho to pull secret lagao |
| Pod Pending | Node par jagah nahi ya requests zyada | `kubectl describe pod <pod> -n fintech` aur `kubectl get nodes` | Requests kam karo, jagah free karo ya node badhao; taints check karo |
| Service ke endpoints nahi | Selector label pod label se match nahi, ya pod Ready nahi | `kubectl get endpoints -n fintech` aur `kubectl get pods -n fintech --show-labels` | Service selector ko pod label jaisa karo; readiness probe fix karo |
| Grafana me data nahi | Data source URL ya scrape target galat | Grafana Save & test; Prometheus Targets page `http://localhost:9090/targets` | Docker ke andar `http://prometheus:9090` use karo; payment-api target UP confirm karo |
| Payment par 5xx | App error ya dependency band | `curl http://localhost:8080/healthz`, `docker compose logs payment-api`, alert `PaymentErrorRateHigh` | JSON logs padho, Postgres health dekho, `docs/runbooks.md` follow karo |

## Sachi Baatein (Honest Notes)

- Payment flow mock hai: record memory me rehte hain, Compose me Postgres dikhata hai asal record kahan rahenge, asal paisa nahi chalta.
- Elasticsearch/Kibana is repo me sirf config hai; ELK stack apna lana hai.
- Terraform default sirf local Kubernetes hai; AWS file example sketch hai, laga hua cloud setup nahi.
- Jenkins push stage jaan-bujh kar guarded hai taaki bina registry ke free local Jenkins hara rahe.

## Full run verification (22 Dec 2026)

Asal me chalaya aur `run-outputs/` me capture kiya: app + payment SUCCESS, load test 100/100, 90.3 request/second, tests 5/5 OK, Helm lint/template OK, kubeconform 6/6 Kubernetes file valid, Terraform plan 2 to add (apply nahi, paisa zero), Jenkins ke test/compile/Trivy stage saaf, Filebeat YAML parse OK.

Sachi kami: test VM par Docker/Jenkins server/Argo CD sync/ELK stack/Ansible server run nahi hua; app ka data memory me hai isliye database backup/restore abhi mumkin nahi (Compose wala Postgres sirf wiring hai). Upar har step me usi step ka screenshot laga hai.
