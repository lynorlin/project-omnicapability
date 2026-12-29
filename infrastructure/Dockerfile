FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY apps ./apps
COPY benchmarks ./benchmarks
COPY core ./core
COPY registry ./registry
COPY capabilities ./capabilities
COPY factory ./factory
COPY integrations ./integrations
COPY models ./models
COPY memory ./memory
COPY packages ./packages
COPY workflows ./workflows
COPY security ./security
COPY sandbox ./sandbox
COPY learning ./learning
COPY observability ./observability
COPY sdk ./sdk

RUN pip install --no-cache-dir -e . --no-deps \
 && useradd --create-home --uid 10001 omniuser \
 && chown -R omniuser:omniuser /app

USER omniuser
EXPOSE 8420
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8420/api/stats', timeout=3)"
CMD ["omni", "serve", "--web", "--host", "0.0.0.0", "--port", "8420"]
