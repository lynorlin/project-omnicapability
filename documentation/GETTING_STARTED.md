# Getting Started with Project Omnicapability

## Installation

```bash
git clone <repository-url>
cd omnicapability
pip install -e . --no-build-isolation --no-deps
```

Optional scientific, vision, and office packages (`numpy`, `scipy`, `sympy`, `networkx`, `pillow`, `opencv-python`, `python-pptx`, `xlsxwriter`) enable the full mathematical, graph, imaging, and office capability suites.

## First Commands

```bash
omni init
omni doctor
omni search "shortest path"
omni run reasoning.search.dijkstra_graph --input-json '{"edges":[{"u":"A","v":"B","w":2},{"u":"B","v":"C","w":3}],"source":"A","target":"C"}'
omni tools verify
```

## Launching Interfaces

- **Web Workbench:** `omni serve --web --port 8420` → open `http://127.0.0.1:8420`
- **Desktop Window (`pywebview`):** `python -m apps.desktop.launcher`
- **MCP Stdio Server:** `omni serve --mcp`
