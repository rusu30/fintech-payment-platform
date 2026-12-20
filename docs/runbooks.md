# Incident Runbooks — Basics → Find the Bottleneck → Solution

Reproduce each incident with the `FAILURE_MODE` env var (ConfigMap
`payment-api-config` or Helm `config.failureMode`), then fix it.

## CrashLoopBackOff

**Basics:** Pod starts, crashes, Kubernetes restarts it with growing delay.
Reproduce: `FAILURE_MODE=crash`.

**Find the Bottleneck:**
```bash
kubectl -n fintech get pods                 # STATUS=CrashLoopBackOff, RESTARTS climbing
kubectl -n fintech logs deploy/payment-api --previous   # last crash logs
kubectl -n fintech describe pod <pod>       # exit code, events, probe failures
```

**Solution:** Read the previous logs first — they name the cause (bad
config, missing secret, app bug). Fix config/code, redeploy via Git
(Argo CD), watch `kubectl -n fintech rollout status deploy/payment-api`.
In this demo: remove `FAILURE_MODE` and sync.

## OOMKilled (exit code 137)

**Basics:** Container exceeded its memory limit; kernel killed it.
Reproduce: `FAILURE_MODE=oom` (limit is 256Mi in the manifests).

**Find the Bottleneck:**
```bash
kubectl -n fintech describe pod <pod>   # Last State: Terminated, Reason: OOMKilled
kubectl -n fintech top pod              # memory trend before the kill
```
Check: is it a leak (memory only grows) or a too-small limit (steady
working set above limit)? Grafana memory panel answers this.

**Solution:** Leak → fix code / roll back. Limit too small → raise
requests/limits from observed usage, not guesses. Redeploy, confirm
restarts stop and memory graph flattens.

## Failed payment spike (HTTP 500)

**Basics:** Payments failing; error-rate alert fires.
Reproduce: `FAILURE_MODE=error`.

**Find the Bottleneck:**
```bash
kubectl -n fintech logs -l app=payment-api | grep '"level": "error"'
curl -s localhost:8080/metrics | grep http_errors_total
```
In Kibana, filter `level:error` and group by message — one message
dominating means one root cause, usually a downstream dependency.

**Solution:** If dependency is down, readiness probe should shed traffic;
fix/restart dependency, then verify error rate returns to zero in Grafana
before closing the incident.

## Slow dependency (latency)

**Basics:** Payments succeed but slowly; p95 latency alert fires.
Reproduce: `FAILURE_MODE=slow` (3s delay per payment).

**Find the Bottleneck:** Compare API latency vs downstream latency in
Grafana; check `kubectl top pod` for CPU saturation; check HPA events —
scaling helps CPU-bound slowness, not a slow dependency.

**Solution:** Fix the dependency or add timeouts/circuit-breaking at the
client; scale replicas only if the bottleneck is our own CPU.
