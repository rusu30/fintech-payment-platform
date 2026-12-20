# Mock Payment API image. Small, non-root, health-checked.
# Pin to a current Python/Alpine line and apply Alpine security updates at
# build time, so the Trivy HIGH/CRITICAL gate in CI stays meaningful:
# the build fails on fixable vulnerabilities instead of shipping them.
FROM python:3.13-alpine

# Apply the latest Alpine security patches available at build time.
RUN apk upgrade --no-cache

# Run as a non-root user (security baseline for any production image).
RUN addgroup -S app && adduser -S app -G app
WORKDIR /app
COPY app/payment_api.py ./payment_api.py
USER app
ENV PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/healthz || exit 1
CMD ["python3", "payment_api.py"]
