# Testing & Verification Contract (`TESTING.md`)

## Verification Requirements

Every countable tool in `MASTER_CAPABILITY_REGISTRY` must satisfy:
1. Valid canonical `ToolSpec` conforming to `registry/schemas/tool_spec.schema.json`.
2. Non-duplicate `capability_fingerprint` validated by `registry/fingerprint.py`.
3. Validated `input_schema` and `output_schema` enforced at runtime by `core/schema.py`.
4. Passing functional tests and negative/invalid-input tests in `tests/`.

## Running the Test Suite

```bash
python -m unittest discover -s tests -v
```

## Running Benchmarks

```bash
python -m benchmarks.run_benchmarks
# or via CLI:
omni benchmark
```

## Test Coverage Areas

- `tests/test_core_infrastructure.py`: Schema validation, duplicate rejection, permission confinement, secret redaction, hash-chain tamper detection, sandbox env scrubbing & timeout, DAG cycle detection, parallel workflows & approval gates, memory isolation, Tool Factory gates, OpenAPI importer, MCP JSON-RPC 2.0 server, FastAPI ASGI endpoints, and Click CLI.
- `tests/test_all_20_departments.py`: End-to-end execution and assertions for verified tools spanning all 20 departments (`software` through `reasoning`).
