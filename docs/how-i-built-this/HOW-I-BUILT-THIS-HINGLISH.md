# Maine Ye Project Kaise Banaya — Fintech Payment Platform

**Author: Sumedh Lokhande — SRE / Platform Engineer**
**Date: 20 December 2026**

Ye document step-by-step batata hai ki maine Fintech Payment Platform
kaise banaya: har step me konsa tool use kiya, kyun chuna, kaise
configure kiya, dusre tools se kaise connect hota hai, aur konsi
command kyun chalayi jati hai. Is tarah likha hai ki koi bhi engineer
— ya koi bhi client — khaali folder se lekar monitored Kubernetes
deployment tak poora build follow kar sake.

**Honest scope:** payments mock (nakli) hain. Asli paisa nahi chalta,
koi asli UPI ya bank integration nahi hai. Project ki value app ke
aaspas ki platform engineering hai — Docker, CI/CD, Kubernetes,
GitOps, monitoring, logging, security scan aur incident runbooks —
bilkul production style me banayi gayi. Poora stack 20 December 2026
ko mere Windows PC par live verify hua: Docker Compose se app,
Postgres, Prometheus aur Grafana uthe; Grafana dashboard live aaya;
aur Kubernetes me 2 pod `1/1 Running` state me chale.

**Poora project ek line me:** payment app → Docker me pack → Jenkins /
GitHub Actions se test + security scan → Argo CD se Kubernetes par
deploy → Prometheus, Grafana aur Kibana se monitoring. Har jagah ek
hi method: **Basics → Find the Bottleneck → Solution**.

---

## Step 1: Pehle app — chhoti si mock payment API

**Tool:** Python 3, sirf standard library (`app/payment_api.py`).

**Ye choice kyun:** project DevOps ke baare me hai, complex
application ke baare me nahi. Bina dependency wali chhoti app padhna
aasan hai, container me daalna aasan hai, aur client call par samjhana
aasan hai. Koi framework install nahi karna, isliye Docker image
chhoti rehti hai aur tests jaha Python hai waha chal jate hain.

**Configure kaise hai:** app do environment variable padhti hai —
`PORT` (default 8080) aur `FAILURE_MODE` (normal use me khaali, Step
13 dekho). Payments memory me rehte hain; Docker Compose wala
Postgres container dikhata hai ki asli records kaha rahenge.

**Endpoints, aur har ek kyun hai:**

| Endpoint | Kyun hai |
|---|---|
| `POST /payments` | Mock payment banao. Body: payer, payee, amount, currency. HTTP 201 aur status SUCCESS milta hai. |
| `GET /payments` aur `GET /payments/<id>` | Payments ki list aur ek payment dekho, taaki demo me dikh sake kya bana. |
| `GET /healthz` | Liveness probe ke liye. Process chal raha hai to hamesha 200. Kubernetes isse atke hue pod ko restart karta hai. |
| `GET /readyz` | Readiness probe ke liye. 200 sirf tab jab pod traffic lene layak ho. Liveness se alag kaam hai, isliye alag endpoint hai. |
| `GET /metrics` | Prometheus metrics plain text me: `payments_created_total`, `payments_amount_total`, `http_requests_total`, `http_errors_total`, `process_uptime_seconds`. |

**Logs:** har log line ek JSON object hai — timestamp, level,
service, message, aur `payment_id`, `amount` jaise fields. JSON kyun?
Kyunki incident ke time Kibana me fields search ho sakte hain
(`level:error`, `payment_id:pay_...`). Plain-text logs me ye search
nahi hota.

**Commands aur kyun:**

```
python3 app/payment_api.py
```
App ko seedha chalata hai, bina Docker ke — code sahi hai ya nahi,
pack karne se pehle check karne ka sabse tez tareeka.

```
curl -X POST localhost:8080/payments -H 'Content-Type: application/json' \
  -d '{"payer":"alice@example.com","payee":"shop@example.com","amount":499,"currency":"INR"}'
```
Ek mock payment banata hai. `curl` isliye, kyunki har machine par
chalta hai aur raw HTTP response dikhata hai — client demo me yahi
chahiye.

**Ye dikhna chahiye:** HTTP 201, `pay_...` jaisi payment id, aur
`"status": "SUCCESS"`.

![Payment API live run — 8 mock payments, sab SUCCESS](screenshots/01-payment-api-live.png)

*Ye dikhna chahiye: payments SUCCESS aa rahe hain, health aur
readiness green hain. Mock payments hain, asli paisa nahi.*

> **Client ko bolne wali line:** "Application jaan-bujh kar chhoti aur
> bina dependency ki hai. Engineering ki value isme hai ki wo kaise
> build, deploy, secure aur monitor hoti hai — wahi main aapko
> dikhaunga."

---

## Step 2: Sabse pehle tests

**Tool:** Python `unittest` (`app/tests/test_payment_api.py`, 5 tests).

**Kyun:** CI tabhi matlab rakhta hai jab chalane ko kuch ho. Tests
payment banana, validation errors (payer/payee missing, galat amount),
health/readiness aur metrics output cover karte hain.

**Connect kaise hota hai:** wahi test command local par, Jenkins me
aur GitHub Actions me chalta hai. Ek command, teen jagah — "mere
laptop par chal raha tha" aur CI ke beech koi farak nahi.

**Command aur kyun:**

```
python3 -m unittest discover -s app/tests -v
```
`-v` har test ka naam print karta hai, taaki fail hone par saaf dikhe
konsa behaviour toota, sirf laal exit code nahi.

**Ye dikhna chahiye:** `Ran 5 tests ... OK`.

> **Client ko bolne wali line:** "Har push par pehle test suite chalta
> hai. Test fail hua to kuch build nahi hota, kuch deploy nahi hota."

---

## Step 3: Docker — app ko image me pack karo

**Tool:** Docker (`Dockerfile`).

**Kyun:** Docker "mere machine par chal raha tha" wali problem khatm
karta hai. Wahi image mere PC par, CI me aur Kubernetes me chalti
hai. Jo test kiya, wahi deploy hota hai.

**Configure kaise hai, line by line:**

- `FROM cgr.dev/chainguard/python:latest` — base image. Neeche Trivy
  wali kahani dekho; ye choice ek asli CI failure ka fix thi.
- `COPY --chown=65532:65532 app/payment_api.py ./payment_api.py` —
  sirf app file image me jati hai, non-root user ke naam par.
- `USER 65532` — container kabhi root se nahi chalta. App compromise
  ho jaye to attacker ko host nahi, ek bina-power wala user milta hai.
- `ENV PORT=8080 PYTHONUNBUFFERED=1` — unbuffered output matlab logs
  turant dikhte hain, incident dekhte time ye bahut kaam aata hai.
- `HEALTHCHECK ... urllib.request.urlopen('http://127.0.0.1:8080/healthz')`
  — Docker khud har 15 second me app check karta hai. Python isliye
  use hua kyunki minimal image me shell aur `wget`/`curl` hai hi nahi.
- `ENTRYPOINT ["/usr/bin/python", "payment_api.py"]` — exec form,
  taaki app PID 1 rahe aur stop signal seedha use mile.

**Trivy wali kahani (asli failure, sahi fix):** pehla CI run Trivy
security gate par fail hua — purani Alpine-based Python image me
HIGH/CRITICAL vulnerabilities thi. Nayi Alpine par jaane se bhi fail
hua. Scan ko kamzor karne ke bajaye maine base image Chainguard ki
minimal Python image se badal di: no shell, no package manager,
patched packages ke saath lagataar rebuild hoti hai. Phir strict gate
pass ho gaya. Seekh: security scan fail ho to image fix karo —
scanner ko chup mat karao.

**Commands aur kyun:**

```
docker build -t fintech-payment-api:local .
```
Image banata hai aur `fintech-payment-api:local` tag lagata hai.
Kubernetes manifests bilkul yahi tag use karte hain, aur
`imagePullPolicy: IfNotPresent` Kubernetes ko bolta hai ki local
image use karo, registry se mat kheecho — isiliye bina registry
account ke local demo chalta hai.

```
docker run --rm -p 8080:8080 fintech-payment-api:local
```
Ek container chalakar port 8080 map karta hai, taaki Compose ya
Kubernetes se pehle ye prove ho jaye ki image akeli bhi chalti hai.

**Ye dikhna chahiye:** JSON log line `payment-api listening` aur
`curl localhost:8080/healthz` par `{"status": "ok"}`.

> **Client ko bolne wali line:** "Image minimal hai, non-root hai,
> health-checked hai. Hamara CI security scan pehli base image par
> fail hua tha, to maine base image badal di — scan gate kabhi kamzor
> nahi kiya."

---

## Step 4: Docker Compose — poora local stack ek command me

**Tool:** Docker Compose (`docker-compose.yml`).

**Kyun:** payment platform kabhi sirf app nahi hota. Compose app,
uska database, metrics aur dashboards ek saath uthata hai, har
machine par ek jaise, ek command se. Ye local/demo environment hai;
Kubernetes production-style environment hai.

**Configure kaise hai — chaar services:**

| Service | Image / build | Port | Kaam |
|---|---|---|---|
| `payment-api` | `Dockerfile` se build, tag `fintech-payment-api:local` | 8080 | Mock payment app |
| `db` | `postgres:16-alpine` | internal | Jaha asli payment records rahenge |
| `prometheus` | `prom/prometheus:latest` | 9090 | Har 15 second me `/metrics` scrape karta hai |
| `grafana` | `grafana/grafana:latest` | 3000 | Dashboards (admin/admin, sirf local) |

**Connect kaise hote hain:** Compose sab services ko ek private
network par rakhta hai jaha har service ka naam hostname ki tarah
kaam karta hai. Isiliye Prometheus `payment-api:8080` scrape karta hai
aur Grafana ka datasource URL `http://prometheus:9090` hai — Docker
ke andar containers ek dusre ko service naam se dhundhte hain,
`localhost` se nahi. Ye sabse aam beginner trap hai: container ke
andar `localhost` matlab container khud.

**Key settings aur kyun:**

- `depends_on: db: condition: service_healthy` — app tab tak rukta
  hai jab tak Postgres apna `pg_isready` healthcheck pass na kare.
  Sirf start order kaafi nahi; database connection lene layak hona
  chahiye.
- `restart: unless-stopped` — Docker restart ke baad app wapas aa
  jata hai, production ki tarah.
- `FAILURE_MODE: "${FAILURE_MODE:-}"` — incident demos shell se on
  hote hain, file edit kiye bina.
- `pgdata` volume — database data container restart ke baad bhi
  bacha rehta hai.
- Prometheus config `observability/prometheus/prometheus.yml` se
  read-only (`:ro`) mount hai, taaki repo file hi ek sach ka source
  rahe.

**Commands aur kyun:**

```
docker compose up --build
```
App image build karke chaaro services foreground me chalata hai,
logs behte hue. Pehle run ke liye best hai, jab sab uthte hue dekhna
ho.

```
docker compose up -d
```
`-d` matlab detached: services peeche chalte hain aur terminal agle
commands ke liye free rehta hai. Roz ka form yahi hai.

```
docker compose ps
docker compose logs -f payment-api
docker compose down
```
`ps` dikhata hai kya chal raha hai aur healthy hai. `logs -f` app ke
JSON logs live follow karta hai — payment fail ho to sabse pehle yahi
dekho. `down` containers saaf tareeke se band karke hatata hai.

**Ye dikhna chahiye:** chaaro container `Started` / `Healthy`.

![Docker Compose up — sab services started](screenshots/08-compose-up.png)

*Ye dikhna chahiye: `docker compose up -d` ke baad payment-api, db,
prometheus aur grafana sab Started ya Healthy.*

> **Client ko bolne wali line:** "Ek command se app, database,
> metrics aur dashboards ek saath uthte hain — har baar wahi stack,
> kisi bhi machine par."

---

## Step 5: Kubernetes manifests — production-style deployment

**Tool:** Kubernetes, plain YAML manifests `k8s/` folder me.

**Kyun:** Compose ek machine par containers chalata hai. Kubernetes
wo manager hai jo production me app ko zinda rakhta hai: pod crash ho
to naya uthata hai; load badhe to replicas badhata hai; naya version
kharab ho to rollback karta hai. Har manifest file ka ek kaam hai:

| File | Kya karti hai | Aise configure kyun hai |
|---|---|---|
| `namespace.yaml` | `fintech` namespace banati hai | Platform ke liye alag kamra. Har command me `-n fintech` chahiye; bhool jao to "No resources found" dikhta hai — classic pehli galti. |
| `configmap.yaml` | `PORT` aur `FAILURE_MODE` settings | Config image ke bahar rehta hai, taaki behaviour bina rebuild badle. Normal deploy me `FAILURE_MODE` khaali rehta hai. |
| `deployment.yaml` | App ki 2 replicas | Do copies, taaki ek pod mar jaye to bhi downtime na ho. |
| `service.yaml` | Stable address `payment-api`, port 80 → 8080 | Pods aate-jate rehte hain, IP badalte rehte hain; Service ka naam kabhi nahi badalta. Type `ClusterIP` matlab sirf internal — kuch galti se public nahi hota. |
| `hpa.yaml` | HorizontalPodAutoscaler, 70% CPU par 2–6 replicas | Load spike aaya? Kubernetes khud pods badha deta hai, phir wapas ghata deta hai. |
| `networkpolicy.yaml` | Default-deny style traffic rules | Sirf same-namespace traffic app tak 8080 par aa sakta hai; egress DNS aur same namespace tak seemit hai. Compromise hua pod bahar freely call nahi kar sakta. |
| `secret.example.yaml` | Sirf placeholder — kabhi apply nahi karna | Secret ki shape dikhati hai. Asli secrets Vault / External Secrets me rehte hain, Git me kabhi nahi. |

**Deployment ki important settings, aur kyun:**

- **Probes:** liveness `GET /healthz` har 10s par atke hue process ko
  restart karta hai; readiness `GET /readyz` har 5s par taiyaar-na-hone
  wale pod ko traffic se hatata hai, bina maare. Do alag kaam, do
  endpoints (Step 1).
- **Resources:** requests `100m` CPU / `128Mi` memory (pod ko
  guaranteed), limits `500m` / `256Mi` (chhat). Limits memory leak ko
  ek contained OOMKilled pod bana dete hain, poora node nahi girta.
- **Security context:** `runAsNonRoot: true`,
  `allowPrivilegeEscalation: false`, `capabilities: drop: ["ALL"]`.
  Pod sabse kam power ke saath chalta hai.
- **Prometheus annotations:** `prometheus.io/scrape: "true"`, port
  8080, path `/metrics` — Prometheus pod ko khud dhundh leta hai.
- **Optional secret:** `DATABASE_URL` Secret se padha jata hai
  `optional: true` ke saath, taaki demo bina asli credentials ke chale
  aur production pattern bhi dikhta rahe.

**Commands aur kyun:**

```
docker build -t fintech-payment-api:local .
```
Image pehle local me honi chahiye, kyunki Deployment
`fintech-payment-api:local` ko `imagePullPolicy: IfNotPresent` ke
saath use karta hai. Ye step chhoda to `ImagePullBackOff` aata hai.

```
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```
`apply` matlab "cluster ko is file jaisa bana do" — zaroorat par
create ya update karta hai, dobara chalana safe hai. Files ek-ek
karke jaan-bujh kar apply hoti hain: poora `k8s/` folder kabhi ek
saath apply nahi hota, kyunki `secret.example.yaml` apply nahi honi
chahiye.

```
kubectl get pods -n fintech
```
Deployment ki health check. `-n fintech` namespace chunta hai; bina
iske tum galat kamre me dekh rahe ho.

```
kubectl port-forward -n fintech svc/payment-api 8081:80
```
Service internal-only hai, isliye port-forward use mere PC ke
`localhost:8081` tak tunnel karta hai testing ke liye. Phir
`curl http://localhost:8081/healthz` par `{"status": "ok"}` aana
chahiye.

```
kubectl delete pod -n fintech -l app=payment-api --wait=false
kubectl get pods -n fintech -w
```
Self-healing demo: pod delete karo aur dekho Kubernetes kuch second
me naya pod utha deta hai. `-w` live watch karta hai. Yahi wo pal hai
jab client ko samajh aata hai Kubernetes kis kaam ka hai.

**Ye dikhna chahiye:** 2 pod, `1/1 Running`, `RESTARTS 0` — 20
December 2026 ko mere Windows PC par verify hua (Docker Desktop
Kubernetes, kubeadm, 1 node, v1.36.1).

![Kubernetes pods running](screenshots/11-kubernetes-pods-running.png)

*Ye dikhna chahiye: chaar manifests apply karne ke baad do
payment-api pod, 1/1 Running.*

> **Client ko bolne wali line:** "Do replicas, health probes, resource
> limits aur least-privilege security ke saath. Pod delete karo to
> Kubernetes khud naya utha deta hai — payments rukte nahi."

---

## Step 6: Helm — manifests ko package karo

**Tool:** Helm chart `helm/fintech-payment/` me.

**Kyun:** plain manifests me replica count aur image tag jaise values
hard-code ho jate hain. Helm unhe `values.yaml` wala chart bana deta
hai, taaki wahi chart dev, staging aur production me alag values ke
saath deploy ho — aur Argo CD (Step 9) use Git se deploy kar sake.

**Configure kaise hai:** `Chart.yaml` chart ka naam batata hai
(`fintech-payment`, version 0.1.0). `values.yaml` me knobs hain:
`replicaCount: 2`, image repository/tag/pullPolicy, service type aur
port, resource requests/limits, `config.failureMode`, aur autoscaling
(enabled, 2–6 replicas, 70% CPU). `templates/` wale templates un
values se Deployment, Service aur HPA render karte hain.

**Commands aur kyun:**

```
helm lint helm/fintech-payment
```
Chart ki galtiyan cluster tak pahunchne se pehle pakadta hai.

```
helm template fintech-payment helm/fintech-payment
```
Wo exact YAML print karta hai jo Helm apply karega. Install se pehle
rendered output hamesha padho — production me surprise nahi chahiye.

```
helm install fintech-payment helm/fintech-payment -n fintech --create-namespace
```
Chart install karta hai, zaroorat ho to namespace bhi banata hai.
Baad ke upgrades `helm upgrade` se nayi values ke saath hote hain;
rollback `helm rollback` se.

**Ye dikhna chahiye:** lint pass aur template me Service, Deployment
aur HPA render hote hue.

![Helm lint, tests aur YAML validation](screenshots/07-helm-tests-validation.png)

*Ye dikhna chahiye: Helm chart lint-clean, 5/5 tests pass, saare
YAML/JSON configs valid.*

> **Client ko bolne wali line:** "Helm deployment ko package karta hai
> taaki har environment ki ek values file replicas, image tag aur
> resources control kare — deploy Git me ek-line ka change ban jata
> hai."

---

## Step 7: Jenkins — CI pipeline as code

**Tool:** Jenkins (`Jenkinsfile`).

**Kyun:** bahut se client environments me Jenkins industry-standard CI
server hai. Pipeline repo me code hai, isliye review hoti hai,
version hoti hai aur dobara banayi ja sakti hai — UI ke clicks nahi
jo koi recreate na kar sake.

**Configure kaise hai — paanch stages:**

1. **Test** — `python3 -m unittest discover -s app/tests -v`. Fail
   fast: toota code build stage tak pahunchta hi nahi.
2. **Build image** — `docker build -t fintech-payment-api:${BUILD_NUMBER} .`
   Har build ko unique, traceable tag milta hai.
3. **Security scan (Trivy)** — `trivy image --severity HIGH,CRITICAL
   --exit-code 1 ...`. Vulnerable image yahi pipeline fail kar deti
   hai, push ya deploy hone se pehle.
4. **Push image** — guarded hai: sirf tab chalta hai jab Jenkins me
   `REGISTRY_URL` aur registry credentials hon. Free local Jenkins par
   pipeline phir bhi green rehti hai; asli registry ke saath
   `--password-stdin` se login hota hai (password command line ya logs
   me kabhi nahi dikhta) aur push hota hai.
5. **GitOps handoff** — wo instruction print karta hai jo Argo CD
   follow karta hai: Helm values me `image.tag` Git me bump karo.
   Jenkins kabhi seedha cluster par deploy nahi karta; Git karta hai.

`post { always }` block har run ke baad local image hata deta hai,
taaki Jenkins agent ki disk na bhare.

**Connect kaise hota hai:** GitHub code rakhta hai → Jenkins test,
build aur scan karta hai → registry image rakhti hai → ek Git commit
Helm tag bump karta hai → Argo CD Kubernetes sync karta hai. Har tool
ka ek kaam.

> **Client ko bolne wali line:** "Jenkins pipeline har change ko test,
> build aur security-scan karti hai. Deployment Git ke through hota
> hai, isliye har release auditable aur reversible hai."

---

## Step 8: GitHub Actions + Trivy — har push par free CI

**Tool:** GitHub Actions (`.github/workflows/ci.yml`) aur Trivy.

**Jenkins aur Actions dono kyun?** Clients ek ya dusra use karte hain.
Actions har push aur pull request par free chalta hai, isliye public
repo hamesha green ya red result dikhata hai. Jenkins wahi pipeline
self-hosted environments ke liye dikhata hai. Checks ek jaise hain.

**Configure kaise hai:** `main` par push aur pull requests par, ek job
`ubuntu-latest` par chalta hai: checkout, Python 3.12 setup, unit
tests, `scripts/validate_yaml.py` se saare Kubernetes/Helm YAML
validate, commit SHA ke tag ke saath Docker image build, phir Trivy
se scan.

**Trivy settings aur kyun:** `severity: HIGH,CRITICAL` aur
`exit-code: "1"` serious vulnerabilities par build fail karte hain.
`ignore-unfixed: true` standard practice hai: jis CVE ka patch abhi
aaya hi nahi, wo har build ko hamesha ke liye nahi rokna chahiye,
lekin jo fix ho sakta hai wo fix hona hi chahiye. Step 3 me bataya
tha — pehle runs is gate par honestly fail hue, aur fix saaf base
image thi; gate strict hi raha.

**Commands aur kyun (local equivalents):**

```
python3 scripts/validate_yaml.py
```
Toota YAML Kubernetes se pehle pakadta hai. Manifest me typo CI me
fail hona chahiye, raat 2 baje ke deploy me nahi.

```
trivy image --severity HIGH,CRITICAL --exit-code 1 fintech-payment-api:local
```
Wahi scan jo CI chalata hai, push karne se pehle local par chalaya
ja sakta hai.

**Ye dikhna chahiye:** Actions tab me green CI run — tests, YAML
validation, build aur Trivy scan sab pass.

> **Client ko bolne wali line:** "Har push automatically test,
> validate aur vulnerability-scan hota hai. Laal pipeline matlab
> change ship nahi hoga — koi exception nahi, koi manual override
> nahi."

---

## Step 9: Argo CD — GitOps deployment

**Tool:** Argo CD (`argocd/application.yaml`).

**Kyun:** agar engineers haath se `kubectl` se deploy karein, to kisi
ko nahi pata asal me kya chal raha hai aur waha kaise pahuncha.
GitOps Git ko sach ka ek source banata hai: Argo CD lagataar cluster
ko repo se compare karta hai aur har farak sync kar deta hai.

**Configure kaise hai:** ek `Application` resource Argo CD ko is repo
(`path: helm/fintech-payment`, branch `main`) aur `fintech` namespace
ki taraf ishara karta hai. `syncPolicy.automated` ke saath
`prune: true` (Git me delete matlab cluster me delete) aur
`selfHeal: true` (cluster me haath se kiye change Git se match karne
ke liye revert ho jate hain). `CreateNamespace=true` pehle sync par
namespace bana deta hai.

**Connect kaise hota hai:** CI image build aur scan karta hai →
`helm/fintech-payment/values.yaml` me image tag bump hota hai → wahi
commit deploy hai. Rollback matlab `git revert`. Audit trail matlab
Git history.

**Command aur kyun:**

```
kubectl apply -f argocd/application.yaml
```
Ek baar chalao, us cluster par jaha Argo CD installed hai. Uske baad
deploys Git badalne se hote hain, kubectl chalane se nahi.

> **Client ko bolne wali line:** "Cluster hamesha Git se match karta
> hai. Har deploy ek commit hai, har rollback ek revert hai, aur
> manual drift khud theek ho jata hai."

---

## Step 10: Terraform — infrastructure as code

**Tool:** Terraform (`terraform/`).

**Kyun:** click karke banaye namespace, quotas aur cloud resources na
review ho sakte hain na dobara banaye ja sakte hain. Terraform unhe
code me declare karta hai, taaki wahi platform kahi bhi ek jaisa
dobara ban sake.

**Configure kaise hai:** `kubernetes` provider local kubeconfig
(default `~/.kube/config`) ki taraf ishara karta hai. Ye labels ke
saath `fintech` namespace aur ek `ResourceQuota` banata hai: requests
2 CPU / 2Gi memory tak, limits 4 CPU / 4Gi tak, zyada se zyada 20
pods. Quotas ek team ke bhaagte hue deployment ko poora cluster
bhookha marne se rokte hain. Variables (`variables.tf`) kubeconfig
path, namespace aur environment ko parameter banate hain;
`outputs.tf` bana hua namespace batata hai. `aws.tf.example` dikhata
hai ki client budget ho to wahi platform AWS EKS par kaise map hoga —
ye example hai, kabhi apply nahi hota, aur default setup koi paid
cloud resource nahi banata.

**Commands aur kyun:**

```
terraform init
terraform validate
terraform plan
terraform apply
```
`init` provider download karta hai. `validate` bina kuch chhuye
syntax check karta hai. `plan` dikhata hai exactly kya badlega —
`apply` ke asli karne se pehle plan hamesha padho.

> **Client ko bolne wali line:** "Infrastructure code hai: namespace
> aur resource quotas declared, reviewed aur reproducible hain — aur
> wahi pattern aapke taiyaar hone par AWS EKS tak badhta hai."

---

## Step 11: Ansible — server setup aur hardening

**Tool:** Ansible (`ansible/site.yml`, `ansible/inventory.example.ini`).

**Kyun:** har client Kubernetes nahi chalata. VM-based deployments ke
liye Ansible servers ko har baar ek jaise taiyaar aur harden karta
hai, iske bajaye ki ek engineer yaad se wiki page follow kare.

**Configure kaise hai:** playbook inventory ke `app_servers` group ko
target karta hai (sirf example IP — asli inventories aur keys kabhi
commit nahi hoti). Tasks: apt cache update, base packages install
(`curl`, `ca-certificates`, `gnupg`, `ufw`, `fail2ban`), Docker aur
`kubectl` install (har ek `creates:` se guarded, taaki dobara chalana
idempotent rahe — playbook dusri baar chalao to kuch nahi badalta),
`ufw` firewall me sirf SSH/HTTP/HTTPS kholo default-deny policy ke
saath, aur SSH password login band karo taaki sirf key-based login
chale. Handler SSH ko sirf tab restart karta hai jab config badli ho.

**Command aur kyun:**

```
ansible-playbook -i inventory.ini site.yml
```
Ek command taaze Ubuntu server ko is platform ke liye taiyaar kar
deta hai. `-i` inventory chunta hai — konsi servers, konsa user.

> **Client ko bolne wali line:** "VM environments ke liye, ek Ansible
> run Docker aur kubectl install karta hai, firewall teen ports tak
> band karta hai, aur SSH ko key-only login par kar deta hai — har
> server par ek jaisa."

---

## Step 12: Prometheus, Grafana, Kibana — monitoring aur logs

**Tools:** Prometheus (`observability/prometheus/`), Grafana
(`observability/grafana/payment-api-dashboard.json`), Filebeat +
Kibana (`observability/kibana/filebeat.yml`).

**Kyun:** jo system dikhta nahi, wo operate nahi hota. Metrics jawab
dete hain "kitne, kitni tez, kitne errors"; logs jawab dete hain
"exactly hua kya". Production ko dono chahiye.

**Prometheus — configure kaise hai:** `prometheus.yml` `payment-api`
job ko `payment-api:8080/metrics` par har 15 second me scrape karta
hai (Docker ke andar service-naam wala address, Step 4; Kubernetes me
pod annotations, Step 5). `alerts.yml` me teen alerts hain, har ek
runbook se juda: `PaymentApiDown` (`up == 0` 1 minute tak, critical),
`PaymentErrorRateHigh` (5xx rate threshold se upar 2 minute tak), aur
`PaymentLatencyHigh` (p95 latency 1 second se upar).

**Grafana — configure kaise hai:** dashboard repo me ek JSON file hai,
Dashboards → New → Import se import hota hai, isliye code ki tarah
version hota hai. Panels payments created, payment rate, HTTP 5xx
rate aur mock amount processed dikhate hain. Datasource Prometheus
hai `http://prometheus:9090` par — container-network wala address,
`localhost:9090` nahi (wo address sirf mere browser ke liye hai). Live
setup se ek practical note: dashboard JSON ko wahi datasource
reference karna chahiye jo Grafana me asal me hai; bilkul isiliye PC
demo guide ke saath ek fixed import file rakhi hai.

**Kibana/Filebeat — configure kaise hai:** Filebeat payment-api
container logs padhta hai, JSON fields ko `payment` object me decode
karta hai (`decode_json_fields`), aur Elasticsearch ko bhejta hai;
Kibana uske upar search UI hai. Kyunki app Step 1 se hi structured
JSON log karti hai, koi nazuk text parsing nahi hai — `level:error`
filter seedha kaam karta hai.

**Commands aur kyun:**

```
curl localhost:8080/metrics
```
Wo raw numbers dikhata hai jo Prometheus scrape karta hai. Ye page
galat hai to dashboard galat hoga — pehle source check karo.

```
docker compose logs -f payment-api
kubectl logs -n fintech -l app=payment-api -f
```
Compose me aur Kubernetes me live logs. `-l app=payment-api` label se
chunta hai, isliye jo pods abhi hain unhi ko follow karta hai.

**Ye dikhna chahiye:** Prometheus target health `up`, payments banane
ke baad Grafana dashboard panels bharte hue, aur datasource test green
aata hua.

![Metrics aur structured JSON logs](screenshots/02-metrics-and-json-logs.png)

*Ye dikhna chahiye: `payments_created_total` badhta hua aur Kibana ke
liye taiyaar JSON log lines.*

![Prometheus payment API ko scrape karta hua](screenshots/03-prometheus-scrape.png)

*Ye dikhna chahiye: Prometheus payment-api scrape kar raha hai, target
health up hai.*

![Grafana Prometheus se jud gaya](screenshots/09-grafana-prometheus-connected.png)

*Ye dikhna chahiye: Save & test ke baad "Successfully queried the
Prometheus API" — Grafana aur Prometheus jud gaye.*

![Grafana dashboard live](screenshots/10-grafana-dashboard.png)

*Ye dikhna chahiye: Grafana me Fintech Payment API dashboard live —
payments, rate, errors aur amount panels.*

> **Client ko bolne wali line:** "Metrics, dashboards, alerts aur
> searchable logs pehle din se built-in hain. Kuch tootta hai to hume
> dashboard par dikhta hai, aapke users ke report karne se pehle."

---

## Step 13: Incident runbooks — jaan-bujh kar todo, kitab se fix karo

**Tool:** app ka `FAILURE_MODE` switch aur `docs/runbooks.md`.

**Kyun:** healthy app to koi bhi deploy kar de. Production skill hai
tooti hui app ko shaanti se, method ke saath fix karna. Isliye app
chaar classic production failures maang par dobara bana sakti hai:

| Setting | Kya hota hai | Production incident |
|---|---|---|
| `FAILURE_MODE=crash` | Startup par exit ho jati hai | CrashLoopBackOff |
| `FAILURE_MODE=oom` | Memory allocate karti rehti hai jab tak 256Mi limit maar na de | OOMKilled, exit code 137 |
| `FAILURE_MODE=slow` | 3-second payment latency | Slow dependency, latency alert |
| `FAILURE_MODE=error` | Payments par HTTP 500, readiness fail | Failed-payment spike, error-rate alert |

Har runbook **Basics → Find the Bottleneck → Solution** follow karta
hai, exact investigation commands ke saath, usi order me jo main use
karta hoon:

```
kubectl get pods -n fintech
kubectl describe pod -n fintech <pod>
kubectl logs -n fintech <pod> --previous
kubectl get events -n fintech --sort-by=.lastTimestamp
kubectl top pods -n fintech
```
`get pods` symptom dikhata hai (CrashLoopBackOff, restarts badhte
hue). `describe` exit codes aur events dikhata hai. `logs --previous`
pichhle crash ke apne shabd dikhata hai — CrashLoopBackOff me sabse
kaam ki ek command. `events` dikhata hai cluster ne kya kiya. `top`
dikhata hai memory ya CPU bottleneck hai ya nahi (leak banam chhoti
limit, yahi OOMKilled ka faisla hai). Phir fix config ya code me hota
hai aur Git ke through redeploy hota hai, aur `kubectl rollout status`
recovery confirm karta hai.

**Ye dikhna chahiye:** `FAILURE_MODE=error` HTTP 500 aur readiness 503
deta hua, aur `FAILURE_MODE=crash` code 1 se exit hota hua — phir
setting hatate hi dono recover hote hue.

![FAILURE_MODE ke saath incident demo](screenshots/05-incident-demo.png)

*Ye dikhna chahiye: error mode 500 deta hua aur crash mode exit hota
hua — wahi incidents jo runbooks fix karte hain.*

> **Client ko bolne wali line:** "Main incidents hone se pehle unki
> practice karta hoon. Har failure mode ka likha hua runbook hai exact
> commands ke saath, taaki raat 2 baje ki page par method mile,
> ghabrahat nahi."

---

## Step 14: Security checklist

**Reference:** `docs/security.md`.

**Is project me implemented hai:** non-root container aur pod,
`allowPrivilegeEscalation: false`, saari capabilities dropped, dono CI
systems me Trivy HIGH/CRITICAL gate, default-deny style NetworkPolicy,
resource limits aur quotas, aur Git me koi secrets nahi — sirf ek
placeholder example file. Secrets ka documented production pattern
HashiCorp Vault hai, External Secrets Operator ke saath Kubernetes
Secrets me sync hota hua; app sirf environment variables padhti hai.

**Kisi asli deployment se pehle:** ingress par TLS, `/payments` par
asli authentication aur rate limiting, payment creation ke liye
idempotency keys, cosign se image signing, Pod Security Standards,
audit logging, aur Postgres backup/restore drills. Ye repo me khule
taur par listed hain — documented agle steps, chhupaye hue gaps nahi.

> **Client ko bolne wali line:** "Security pipeline aur manifests me
> hai, baad me jodi hui nahi: scanned images, least-privilege pods,
> network policies, aur Git me koi secrets nahi."

---

## Step 15: Publishing — proof jo client khud verify kar sake

**20 December 2026 ko liye gaye steps:**

1. Public GitHub repository:
   https://github.com/rusu30/fintech-payment-platform — architecture
   diagram, tools-and-why table, live-run screenshots, PDF guide, PC
   demo guide, aur ye document English aur Hinglish versions me,
   README ke saath.
2. GitHub Actions par CI green, Trivy gate ke saath (Step 8).
3. Website Work page card: https://sumedhlokhande.in/work/
4. Upwork portfolio item cover image aur PDF guide ke saath; Fiverr
   gig gallery image.
5. Facebook (personal profile), Instagram aur X par launch posts.
6. Usi shaam mere Windows PC par live verification: Compose stack up,
   Grafana dashboard live, Kubernetes 2 pod `1/1 Running`.

Upar ki har cheez links kholkar check ho sakti hai. Kuch bhi asli
payments, asli clients ya production traffic ka daava nahi karta.

> **Client ko bolne wali line:** "Meri baat par mat jaiye — repo
> kholiye, runbooks padhiye, pipeline dekhiye. Proof public hai."

---

## Command cheat-sheet (main kya chalata hoon, aur kyun)

| Command | Kyun |
|---|---|
| `python3 -m unittest discover -s app/tests -v` | Kuch build karne se pehle prove karo code chalta hai |
| `docker build -t fintech-payment-api:local .` | Wahi exact image banao jo Kubernetes chalayega |
| `docker compose up -d` | Poora local stack peeche chalao |
| `docker compose logs -f payment-api` | JSON logs live dekho |
| `kubectl apply -f k8s/<file>.yaml` | Cluster ko file jaisa banao (secret example kabhi nahi) |
| `kubectl get pods -n fintech` | Pehli check: kya chal raha hai, kya toota hai |
| `kubectl describe pod -n fintech <pod>` | Exit codes aur events — pod kyun mara |
| `kubectl logs -n fintech <pod> --previous` | Pichhle crash ki apni log lines |
| `kubectl top pods -n fintech` | CPU/memory — leak hai ya chhoti limit? |
| `kubectl port-forward -n fintech svc/payment-api 8081:80` | Internal Service tak mere PC se pahuncho |
| `helm lint` / `helm template` / `helm install` | Chart check karo, preview karo, phir deploy karo |
| `terraform plan` phir `terraform apply` | Har infrastructure change hone se pehle padho |
| `ansible-playbook -i inventory.ini site.yml` | Ek run me server taiyaar aur harden karo |
| `trivy image --severity HIGH,CRITICAL --exit-code 1 <image>` | Security gate, local par bhi chalaya ja sakta hai |

**Basics → Find the Bottleneck → Solution.**

*Sumedh Lokhande — SRE / Platform Engineer · https://sumedhlokhande.in/work/ · YouTube: https://youtube.com/@sumedhlokhande*
