# Technical Debt (`TECHNICAL_DEBT.md`)

1. **Optional Default Subprocess Mode for Untrusted Python Tools:** `sandbox/runner.py` now provides `run_python_worker_subprocess` with OS process kill on timeout (`computer.system.subprocess_sandbox_probe` uses it); wiring an opt-in `execution_mode="subprocess"` flag on `ToolSpec` so all heavy/untrusted Python tools can spawn worker processes automatically is queued next.
2. **Pure-Python N-Gram Semantic Discovery:** `DiscoveryEngine` currently pairs SQLite FTS5 BM25 with character 3-gram/word TF-IDF cosine similarity for zero-dependency portability. Adding optional local dense embeddings (`sqlite-vec` / `Qdrant`) will improve synonym recall at 50k scale.
3. **Multi-Language Tree-Sitter Bindings:** `capabilities/software/` currently parses Python natively via `ast` and Luau via regex rules; adding `tree-sitter` wheels for JS/TS/Rust/Go/C++ is queued for Phase 2.
4. **Browser/UI Automated Visual Regression:** Currently FastAPI routes are tested via ASGI requests; adding headless Playwright UI tests is queued once Node/Playwright is available.
