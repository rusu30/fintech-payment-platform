# Mock Payment API image. Minimal, non-root, health-checked.
# Chainguard's Python image is a minimal, continuously rebuilt runtime
# (no shell, no package manager), which keeps the Trivy HIGH/CRITICAL
# gate in CI meaningful instead of shipping known-vulnerable packages.
FROM cgr.dev/chainguard/python:latest

WORKDIR /app
COPY --chown=65532:65532 app/payment_api.py ./payment_api.py
USER 65532
ENV PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD ["/usr/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz')"]
ENTRYPOINT ["/usr/bin/python", "payment_api.py"]
