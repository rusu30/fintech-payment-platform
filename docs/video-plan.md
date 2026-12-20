# Video Plan — Production Down Hai: Fintech Platform Series

Documentation comes in three types for this project: **video** (this plan),
**PDF guide** (`docs/Fintech-Payment-Platform-Guide.pdf`, regenerated from
`docs/guide.md` via `scripts/build_pdf.py`), and **README** (repo root).

Format rules (Sumedh's standing rules):
- Long episode 7:00 PM IST, horizontal 16:9, step-by-step screen layout,
  step bar on top, exact commands below, normal-speed energetic Hinglish
  narration + low copyright-free background music.
- Short teaser 5:00 PM IST, vertical 9:16, avatar + the incident moment.
- Thumbnail: 3–5 huge high-contrast words + Sumedh's face + accent badge.
- Every episode: Basics → Find the Bottleneck → Solution on screen,
  repo + blog links in description, playlist "Production Down Hai |
  DevOps Tutorials", subtitles EN/HI/TE/TA/MR, playback verified after upload.

## Episodes

### Ep 1 — Fintech Payment Platform: Full DevOps Setup Tour
- Hook: "Payment system ka pura DevOps setup — zero budget me"
- Thumbnail: PAYMENT SYSTEM LIVE?
- Screen: architecture diagram, repo tour, tools table, honest mock note
- Short teaser: "NPCI-style platform, ghar baithe banaya"

### Ep 2 — Docker + Compose: Payment API + Grafana in One Command
- Hook: "Ek command, payment API aur dashboard dono live"
- Thumbnail: 1 COMMAND = LIVE
- Commands: `docker compose up --build`, curl create payment, Grafana tour
- Short teaser: payment create karke metrics badhte dikhana

### Ep 3 — Kubernetes Deploy with Helm (Probes, HPA, Limits)
- Hook: "Production style deploy — 2 replicas, auto-scale ready"
- Thumbnail: K8S DEPLOY DONE
- Commands: `helm install`, `kubectl get pods -w`, `kubectl top pod`
- Short teaser: pod delete kiya, Kubernetes ne khud wapas banaya

### Ep 4 — CrashLoopBackOff: Live Incident Fix
- Hook: "Pod crash kar raha hai — logs ne culprit pakda"
- Thumbnail: POD CRASHING? FIX
- Commands: `FAILURE_MODE=crash`, `kubectl logs --previous`, fix + rollout
- Short teaser: CrashLoopBackOff status close-up + one-command diagnosis

### Ep 5 — OOMKilled Exit Code 137: Memory Leak Hunt
- Hook: "Memory leak ne pod mara — graph ne sach bataya"
- Thumbnail: OOMKILLED 137
- Commands: `FAILURE_MODE=oom`, `kubectl describe pod`, Grafana memory panel
- Short teaser: 137 exit code ka matlab 30 second me

### Ep 6 — Jenkins Pipeline + Trivy Security Scan
- Hook: "Vulnerable image ko production se pehle roka"
- Thumbnail: PIPELINE NE ROKA
- Screen: Jenkinsfile stages — test, build, Trivy gate, push guard
- Short teaser: red pipeline vs green pipeline

### Ep 7 — Argo CD GitOps: Git Push = Deploy
- Hook: "kubectl nahi — Git push se deploy hota hai"
- Thumbnail: GIT PUSH = DEPLOY
- Screen: replica count Git me badla, cluster khud sync hua, rollback demo
- Short teaser: Argo CD sync animation

### Ep 8 — Prometheus + Grafana: Alert Before the User
- Hook: "User se pehle alert aaya — yahi monitoring hai"
- Thumbnail: ALERT AA GAYA
- Screen: dashboard JSON import, alert rules, error-rate alert live fire
- Short teaser: payment fail spike graph par

### Ep 9 — Kibana Logs: Error Found in One Minute
- Hook: "Hazaaro logs me error 1 minute me dhundha"
- Thumbnail: LOGS ME CHHUPA ERROR
- Screen: JSON logs, Filebeat config, Kibana filter `level:error`
- Short teaser: structured log vs plain log difference

### Ep 10 — Terraform + Ansible: Infrastructure as Code
- Hook: "Server aur namespace bhi code se banta hai"
- Thumbnail: INFRA = CODE
- Commands: `terraform validate/plan`, Ansible playbook walkthrough, hardening
- Short teaser: "manual setup band, playbook chalao"

### Ep 11 — Project 2 Launch: Dagster + Superset + Kubeflow
- Hook: "Data platform series shuru — DAG fail, re-run, dashboard"
- Thumbnail: DATA PLATFORM LIVE
- Screen: Project 2 plan, Dagster scheduling/fault-check demo outline
- Short teaser: failed DAG re-run moment

## Publishing checklist per episode

- [ ] Video + Short + blog post (sumedhlokhande.in) same evening
- [ ] Instagram/Facebook (Sumedh Sumedh only)/X posts with links
- [ ] Playlist add, pinned comment with repo + PDF guide link
- [ ] Playback verified on every platform before reporting done
