# Security — Fintech Payment Platform

## What is implemented

- **Non-root container**, `allowPrivilegeEscalation: false`, all Linux
  capabilities dropped (Dockerfile + Deployment securityContext).
- **Trivy scan gate** in Jenkins and GitHub Actions: HIGH/CRITICAL
  vulnerabilities fail the build.
- **NetworkPolicy**: default-deny style ingress/egress for the API pods.
- **Resource limits + quotas**: contain leaks and noisy neighbours.
- **No secrets in Git**: only `k8s/secret.example.yaml` with placeholders.

## Secrets pattern (Vault)

Production pattern: HashiCorp Vault stores DB credentials; External
Secrets Operator (or Vault Agent Injector) syncs them into Kubernetes
Secrets; the app only reads env vars. Rotate by updating Vault — pods
pick up new values on restart, nothing is committed to Git.
Local demo uses the example Secret / Compose env values only.

## Checklist before any real deployment

- [ ] TLS on ingress, HSTS, secure headers
- [ ] Real auth (API keys/OAuth) + rate limiting on `/payments`
- [ ] Idempotency keys for payment creation
- [ ] Image signing (cosign) + admission policy verification
- [ ] Pod Security Standards: restricted namespace labels
- [ ] Audit logging and log retention policy
- [ ] Backups + restore drill for Postgres
- [ ] Dependency and base-image update automation (Dependabot/Renovate)
