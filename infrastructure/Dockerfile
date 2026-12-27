FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY apps ./apps
COPY core ./core
COPY registry ./registry
COPY capabilities ./capabilities
COPY factory ./factory
COPY integrations ./integrations
COPY models ./models
COPY memory ./memory
COPY workflows ./workflows
COPY security ./security
COPY sandbox ./sandbox
COPY learning ./learning
COPY observability ./observability
COPY sdk ./sdk

RUN pip install --no-cache-dir -e .

EXPOSE 8420
CMD ["omni", "serve", "--web", "--host", "0.0.0.0", "--port", "8420"]
