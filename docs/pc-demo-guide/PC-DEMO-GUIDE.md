# Fintech Payment Platform — PC par chalana, Dashboard, Kubernetes Demo

**Author: Sumedh Lokhande**
**Date: 20 December 2026**

Ye guide zero-level ke liye hai. Har step me likha hai: kya karna hai, kaunsa command chalana hai, aur sahi hua to screen par kya dikhna chahiye. Screenshots asli run ke hain — 20 Dec 2026 ki raat ko Windows PC par khud chalakar liye gaye.

**Honest scope:** Ye ek mock payment platform hai. Payments nakli (mock) hain, asli paisa nahi chalta. Lekin platform bilkul production style ka hai — Docker, Kubernetes, Jenkins, Argo CD, Prometheus, Grafana, Kibana, Terraform, Ansible, security scan aur incident runbooks ke saath.

**Ek line me poora project:** Payment app → Docker me pack → Jenkins test + security scan → Argo CD se Kubernetes par deploy → Prometheus/Grafana/Kibana se monitoring. Basics → Find the Bottleneck → Solution.

---

## Kya chahiye (pehle se install)

1. **Docker Desktop** — docker.com se, free hai. App ko container me chalane ke liye.
2. **Git** — git-scm.com se, free hai. Project download (clone) karne ke liye.
3. **VS Code** — code dekhne/edit karne ke liye.
4. Ek **PowerShell** window — Start menu me "PowerShell" likho.

Samjho teen shabd:
- **Container** = app ka band dibba, jisme app aur uski saari zaroorat pack hai. Kisi bhi PC par waisa hi chalega.
- **Image** = dibbe ka design/photo. Container usi image se banta hai.
- **Dashboard** = dukaan ke counter jaisi screen, jaha ek nazar me dikhta hai kitne payment hue, kitne fail, system chal raha hai ya gira.

---

## Step 1: Project clone karo (download karo)

Docker Desktop pehle chalu kar lo. Whale wala icon stable ho jaye, tab PowerShell me:

```
git clone https://github.com/rusu30/fintech-payment-platform
cd fintech-payment-platform
```

`git clone` matlab GitHub se project ki copy apne PC par lao. `cd` matlab us folder ke andar jao.

**Ye dikhna chahiye:** "Cloning into 'fintech-payment-platform'..." aur 100% done. Phir prompt me folder ka naam dikhega.

![Step 1 — Clone ho gaya, docker compose up likha hai](screenshots/01-clone.png)

> Note: Project ko `C:\Windows\system32` me mat rakho, Documents jaise apne folder me rakho. Galti se system32 me clone ho jaye to kaam chalega, baad me folder move kar lena.

---

## Step 2: Docker Compose se sab chalao

```
docker compose up
```

Is ek command se 4 cheezein ek saath uthengi:
- **payment-api** — hamari payment app (port 8080)
- **db** — Postgres database
- **prometheus** — numbers ginne wala (port 9090)
- **grafana** — dashboard dikhane wala (port 3000)

Pehli baar images download hongi, 2–3 minute lag sakta hai. Bahut saari lines aayengi — ye logs hain, matlab sab chal raha hai. **Is window ko band mat karna.**

**Ye dikhna chahiye:** Grafana ke logs beh rahe hain, Docker Desktop me `fintech-payment-platform` ke saamne hara (green) dot hai.

![Step 2 — Compose chal raha hai, containers green](screenshots/02-compose-running.png)

### `-d` ka matlab

```
docker compose up -d
```

`-d` matlab **detached** — peeche chalao, window free rakho. Roz ke use me yahi behtar hai, kyunki usi window me aage ke command chala sakte ho.

**Ye dikhna chahiye:** Chaaro container `Started` / `Healthy` likhe aayein — payment-api, db, prometheus, grafana.

![Step 2 — docker compose up -d, sab Started/Healthy](screenshots/13-compose-up-d.png)

---

## Step 3: Grafana kholo

Browser me kholo: **http://localhost:3000**

Login:
- Username: `admin`
- Password: `admin`

Naya password mangega to **Skip** kar do (ye sirf local demo hai).

Grafana pehli baar **khaali** milega. Ghabrana mat — dashboard apne aap nahi aata, do chhote one-time step hain: pehle Prometheus jodo (Step 4), phir dashboard import karo (Step 5).

---

## Step 4: Prometheus ko Grafana se jodo (Data Source)

Grafana ko numbers Prometheus se milte hain. Pehle dono ko jodna padta hai:

1. Left menu me **Connections** kholo.
2. **Add new connection** par click karo.
3. Search me **Prometheus** likho, card par click karke **Add new data source** dabao.
4. URL wale box me likho: `http://prometheus:9090`
5. Neeche scroll karke **Save & test** dabao.

**Ye dikhna chahiye:** Connections page par "Add new connection" wala card.

![Step 4 — Grafana Connections page](screenshots/03-grafana-connections.png)

### Sabse aam galti — ye mat karna

`prometheus:9090` ko **browser ke address bar** me likh doge to ye error aayega: "This site can't be reached" (DNS error). Kuch toota nahi hai, bas jagah galat hai.

![Aam galti — prometheus:9090 browser me likh diya](screenshots/04-aam-galti-browser-url.png)

Farak yaad rakho:
- **Browser me** Prometheus dekhna hai to: `http://localhost:9090`
- **Grafana ke form me** URL likhna hai to: `http://prometheus:9090` — kyunki Grafana Docker ke andar hai aur dusre container ko **naam** se pehchanta hai, localhost se nahi.

**Ye dikhna chahiye:** Form ke "Prometheus server URL" box me `http://prometheus:9090` likha hai.

![Step 4 — Form me sahi URL](screenshots/05-prometheus-form-url.png)

**Ye dikhna chahiye:** Save & test ke baad hara message — "Successfully queried the Prometheus API."

![Step 4 — Save & test green ho gaya](screenshots/06-save-test-green.png)

---

## Step 5: Dashboard import karo

1. Grafana menu (☰) → **Dashboards** → **New → Import**
2. **Upload dashboard JSON file** me dashboard file chuno.
3. Prometheus select karne ko bolega — wahi chuno jo Step 4 me banaya tha.
4. **Import** dabao.

> **Trap note:** Repo ki `observability/grafana/payment-api-dashboard.json` file me data source ka fixed ID (`uid: "prometheus"`) likha hai. Tumhare Grafana me haath se banaya Prometheus dusra ID lega, to purani file import karne par graph "No data" dikhayega. Isiliye **fixed file** use karo: `payment-api-dashboard-fixed.json` (is guide ke saath rakhi hai / project ke `docs/pc-demo-guide/` folder me). Fixed file import par Prometheus chunne ko bolti hai, isliye hamesha chalti hai. Agar purani file already import kar li hai aur "No data" dikh raha hai, to fixed file import karke **Overwrite** kar do.

**Ye dikhna chahiye:** "Fintech Payment API" dashboard khula hai — Payments created **0**, Mock amount **0**, errors wala graph. Zero isliye hai kyunki abhi tak koi payment banaya hi nahi. Dashboard live hai, bas data aana baki hai.

![Step 5 — Dashboard aa gaya, abhi 0 payments](screenshots/07-dashboard-zero.png)

---

## Step 6: Payment banao, dashboard badlega

Ek **nayi PowerShell window** kholo (purani wali band mat karna). Ye command copy-paste karke Enter dabao:

```
Invoke-RestMethod -Method Post -Uri http://localhost:8080/payments -ContentType "application/json" -Body '{"payer":"sumedh@upi","payee":"shop@upi","amount":500,"currency":"INR"}'
```

Samjho command: `Invoke-RestMethod` = PowerShell se app ko request bhejo. `-Method Post` = naya payment banao. Body me payer (dene wala), payee (lene wala), amount 500, currency INR.

**Ye dikhna chahiye:** Jawab me `status: SUCCESS` aur ek payment id (jaise `pay_...`).

Phir Grafana dashboard par wapas aao aur **refresh** dabao:
- Payments created: **1**
- Mock amount processed: **500**
- HTTP errors: **0**

2–3 baar alag amount se command chalao (amount badal kar), graph banta dikhega. Yahi client demo ka pehla hissa hai: "Sir, payment banaya, dashboard me dikh gaya."

---

## Step 7: Kubernetes chalu karo

**Kubernetes kya hai:** Docker me app ek container me chala. Kubernetes usi app ko sambhalne wala manager hai — pod gire to naya uthata hai, load badhe to copies badhata hai. **Pod** matlab Kubernetes me chalta hua app ka ek unit (ek copy).

1. **Docker Desktop** → Settings (gear icon) → left side **Kubernetes**
2. **Enable Kubernetes** par tick karo → **Apply & restart**
3. 2–3 minute ruko.

### Agar "Failed to start" aaye (kind wala tareeka fail ho)

Ye Docker Desktop ki aam dikkat hai, tumhari galti nahi.

![Step 7 — kind cluster Failed to start](screenshots/08-kubernetes-kind-failed.png)

Fix:
1. Neeche **"Choose cluster provisioning method"** me **Kubeadm** select karo.
2. **Apply** dabao. Docker Desktop restart hoga.

![Step 7 — Kubeadm select kiya](screenshots/09-kubeadm-select.png)

**Ye dikhna chahiye:** Cluster ke saamne hara dot aur **Running** — kubeadm, 1 node, v1.36.1.

![Step 7 — Cluster Running ho gaya](screenshots/10-cluster-running.png)

> Dhyaan: Kubernetes enable/reset par Docker restart hota hai, to compose wale container (Grafana dashboard) band ho sakte hain aur banaya payment gayab ho sakta hai. Ghabrana mat — `docker compose up -d` se sab wapas aa jayega.

![Docker restart par compose Stopping/Stopped](screenshots/11-compose-stopping.png)

Check karo manager taiyaar hai:

```
kubectl get nodes
```

**Ye dikhna chahiye:** Ek line jisme **Ready** likha ho.

---

## Step 8: Project ko Kubernetes par chalao

PowerShell me ek-ek karke:

```
cd fintech-payment-platform
docker build -t fintech-payment-api:local .
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl get pods -n fintech
```

Har line ka matlab:
- `docker build -t fintech-payment-api:local .` = app ki image banao, naam `fintech-payment-api:local`. **Ye step chhoda to ImagePullBackOff error aayega**, kyunki Kubernetes ko image milegi hi nahi.
- `kubectl apply -f ...` = Kubernetes ko bolo "ye chalao". Namespace = alag kamra (`fintech`), ConfigMap = settings, Deployment = app ki kitni copy chalegi, Service = app ka address.
- `kubectl get pods -n fintech` = `fintech` kamre me pods dekho.

> **Warning:** Poora folder `kubectl apply -f k8s/` mat chalao. Usme `secret.example.yaml` hai — wo sirf example hai, apply karna galat practice hai. Sirf upar wali 4 file chalao.

### Namespace wala lesson

Agar `kubectl get pods` chalao bina `-n fintech` ke, to aayega: **"No resources found in default namespace."** Matlab tum galat kamre me dekh rahe ho. Hamare pods `fintech` kamre me hain, isliye `-n fintech` likhna padta hai. Ye galti har DevOps wala karta hai.

**Ye dikhna chahiye:** 2 pod, dono `1/1 Running`, RESTARTS 0.

![Step 8 — Image build, 4 apply, 2 pod Running](screenshots/12-pods-running.png)

---

## Step 9: Kubernetes wale app ko check karo (port-forward)

Kubernetes wala app `localhost:8080` par nahi khulega — wo compose wala hai. Kubernetes wale ko check karne ke liye:

```
kubectl port-forward -n fintech svc/payment-api 8081:80
```

Ye command chalta rahega. Browser me kholo: **http://localhost:8081/healthz**

**Ye dikhna chahiye:** `{"status": "ok"}` — matlab app Kubernetes par live hai. Kaam ho jaye to PowerShell me **Ctrl+C** dabakar port-forward band karo.

---

## Step 10: Pod delete demo — self-healing dikhao

Ye demo ka sabse bada point hai. Ek pod jaan-bujh kar girao:

```
kubectl delete pod -n fintech -l app=payment-api --wait=false
kubectl get pods -n fintech -w
```

`-w` matlab live dekho. Kuch second me Kubernetes **khud naya pod utha dega** aur wapas 2 pod `Running` ho jayenge. Ctrl+C se bahar aao.

Client ko bolne wali line: *"Sir, pod gira to system khud naya utha deta hai, payment rukta nahi."*

### Pod ke andar jana hai to?

Pod ke andar jaane ka command `kubectl exec` hai, lekin hamari image **Chainguard** wali hai — usme shell jaan-bujh kar nahi rakha, security ke liye. Client poochhe to bolna: *"Production image me shell nahi rakhte, hacker ko rasta nahi milta."*

Andar dekhne ke tareeke:
```
kubectl logs -n fintech -l app=payment-api
kubectl describe pod -n fintech -l app=payment-api
kubectl debug -n fintech -it <pod-naam> --image=busybox --target=payment-api -- sh
```
Debug container ke andar `ls`, `env`, `ps` chalao, bahar aane ke liye `exit` likho. Pod ka taaza naam pehle `kubectl get pods -n fintech` se dekh lena — naam har baar badalta hai.

---

## Step 11: Problem aaye to investigation ka order

Jab bhi production down ho, yahi order yaad rakho — ye 5 command 90% problem pakad lete hain:

```
kubectl get pods -n fintech
kubectl describe pod -n fintech <pod-naam>
kubectl logs -n fintech <pod-naam> --previous
kubectl get events -n fintech --sort-by=.lastTimestamp
kubectl top pods -n fintech
```

- `get pods` = kaun chal raha hai, kaun gira (CrashLoopBackOff / OOMKilled / ImagePullBackOff yahi dikhta hai)
- `describe pod` = poori report, neeche Events me wajah
- `logs --previous` = pichhle crash ki diary — CrashLoopBackOff me yahi kaam aata hai
- `get events` = cluster me abhi kya-kya hua
- `top pods` = CPU/RAM kitna kha raha hai — OOMKilled (exit code 137) ki jaanch yahi se

Aur kaam ke command:
```
kubectl get svc -n fintech
kubectl get deploy -n fintech
kubectl logs -n fintech -l app=payment-api -f
kubectl rollout restart deploy/payment-api -n fintech
kubectl rollout status deploy/payment-api -n fintech
kubectl scale deploy/payment-api -n fintech --replicas=3
```

Basics → Find the Bottleneck → Solution.

### vi editor se bahar kaise niklein

vi me atakna sabse mashhoor dikkat hai:
- Bina save kiye bahar: **Esc** dabao, phir `:q!` likho, **Enter**
- Save karke bahar: **Esc** dabao, phir `:wq` likho, **Enter**

Yaad rakho: `q` = quit, `w` = write (save), `!` = zabardasti. Esc dabana mat bhoolna.

---

## Band kaise karein

Docker Compose wala hissa band karna:
```
docker compose down
```

Kubernetes wala hissa band karna (poora `fintech` kamra saaf):
```
kubectl delete namespace fintech
```

Dobara chalana ho to Step 2 (`docker compose up -d`) aur Step 8 (4 apply) phir se kar do. Image dobara banane ki zaroorat nahi, jab tak code na badlo.

---

## Aam errors aur fix

| Error | Matlab | Fix |
|---|---|---|
| Browser me "This site can't be reached" (DNS error), `prometheus:9090` par | URL browser me likh diya, form me nahi | Grafana form me `http://prometheus:9090` likho. Browser me Prometheus dekhna hai to `localhost:9090` |
| Dashboard par "No data" | Dashboard file ka data source ID match nahi hua | Fixed file `payment-api-dashboard-fixed.json` import karke Overwrite karo, Prometheus select karo |
| "No resources found in default namespace" | Galat kamre (namespace) me dekh rahe ho | Command me `-n fintech` lagao |
| Pod `ImagePullBackOff` | Kubernetes ko `fintech-payment-api:local` image nahi mili | Pehle `docker build -t fintech-payment-api:local .` chalao, phir pods dekho |
| Pod `CrashLoopBackOff` | App baar-baar crash ho raha hai | `kubectl logs -n fintech <pod> --previous` aur `describe pod` se wajah dekho |
| Pod `OOMKilled`, exit code 137 | RAM limit se zyada kha gaya | `kubectl top pods -n fintech` dekho; limit badhao ya memory leak fix karo |
| Kubernetes "Failed to start" (kind) | Docker Desktop ka kind tareeka fail hua | Settings → Kubernetes → **Kubeadm** select karo → Apply |
| Docker restart ke baad Grafana band / payment gayab | Compose container ruk gaye | `docker compose up -d` chalao, sab wapas aayega |
| Grafana khaali khula | Dashboard import hi nahi kiya | Step 4 (Prometheus jodo) + Step 5 (dashboard import) karo |

---

## Client ko 5-minute demo script

Screen share karke, is order me bolo aur dikhao:

1. **Payment banao** — "Sir, ek payment karke dikhata hoon." Command chalao, **SUCCESS** dikhao.
2. **Dashboard kholo** — "Dekho, Grafana graph me payment dikh gaya, errors zero hain. Yahi monitoring hai — Prometheus numbers ginta hai, Grafana dikhata hai."
3. **Pipeline batao** — "Code GitHub par jata hai, Jenkins/GitHub Actions test aur Trivy security scan chalata hai. Scan fail ho to image aage nahi jati — ek baar meri pipeline scan par fail hui thi, maine image patch karke green ki, scan band nahi kiya."
4. **Pod girao** — "Ab jaan-bujh kar ek pod delete karta hoon." Delete karo, naya pod uthte dikhao. "Kubernetes khud naya pod utha deta hai, payment rukta nahi."
5. **Logs dikhao** — "Error aaye to hum yaha se pakadte hain." `kubectl logs` dikhao.
6. **Band karo is line par** — "Basics → Find the Bottleneck → Solution. Yahi mera kaam hai — production down ho to pehle wajah, phir fix."

Repo + PDF guide: https://github.com/rusu30/fintech-payment-platform
Portfolio: https://sumedhlokhande.in/work/

---

*Fintech Payment Platform — mock payments, production-style DevOps. Docker, Kubernetes, Helm, Jenkins, Argo CD, Terraform, Ansible, Prometheus, Grafana, Kibana.*
