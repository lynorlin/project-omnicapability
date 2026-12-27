# API & SDK Reference

## Python SDK (`sdk/client.py`)

```python
from pathlib import Path
from sdk.client import OmniClient

client = OmniClient(workspace_root=Path("."))
matches = client.search("wcag contrast", limit=5, verified_only=True)
res = client.run("design.color.wcag_contrast", {"foreground": "#111111", "background": "#FFFFFF"})
print(res.output)
```

## Workbench REST API (`apps/dashboard/server.py`)

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | `GET` | Editorial Workbench web interface |
| `/api/stats` | `GET` | Registry counts, 20-department targets, telemetry summary |
| `/api/tools` | `GET` | Hybrid FTS5 + dense vector + n-gram discovery (`q`, `category`, `verified_only`, `limit`) |
| `/api/tools/{tool_id}` | `GET` | Full canonical `ToolSpec` JSON |
| `/api/run` | `POST` | Execute tool (`{tool_id, arguments}`) with schema/permission enforcement |
| `/api/workflow/run` | `POST` | Execute typed DAG `WorkflowSpec` (`{workflow, inputs}`) |
| `/api/feedback` | `POST` | Record bounded `[-1, +1]` discovery ranking feedback |
| `/api/traces` | `GET` | Recent execution traces |
| `/api/audit` | `GET` | Hash-chained audit integrity verification & entries |
| `/api/doctor` | `GET` | Hardware, toolchain, and model-provider diagnostics |

## TypeScript SDK (`sdk/typescript/index.ts`)

```ts
import { OmniHttpClient } from "@omnicapability/sdk";

const omni = new OmniHttpClient("http://127.0.0.1:8420");
const hits = await omni.searchTools("dpll sat");
const out = await omni.runTool("reasoning.constraints.dpll_sat_solve", { clauses: [[1, 2], [-1, 2]] });
```
