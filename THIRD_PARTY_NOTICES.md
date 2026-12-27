# Third-Party Notices & Dependency License Inventory

Project Omnicapability core source code is licensed under **Apache-2.0**.

## Core Runtime Dependencies

| Package | License | Role |
|---|---|---|
| Python 3.12 Standard Library (`sqlite3`, `ast`, `wave`, `struct`, `zipfile`, `hashlib`, `hmac`, `csv`, `xml`, `html`, `difflib`, `ipaddress`) | PSF-2.0 | Registry FTS5, AST parsing, audio PCM, hashing, archives, CIDR math, stdlib runtime |
| `PyYAML` | MIT | Taxonomy, workflow, and YAML catalog parsing |
| `Pydantic` | MIT | Canonical `ToolSpec` and `WorkflowSpec` validation |
| `Click` | BSD-3-Clause | `omni` CLI interface |
| `FastAPI` | MIT | Workbench REST API server |
| `Uvicorn` | BSD-3-Clause | ASGI web server |

## Optional Scientific, Vision, Graph & Office Capabilities

| Package | License | Used By |
|---|---|---|
| `NumPy` | BSD-3-Clause | Dense vector index, linear algebra, FFT, K-Means |
| `SciPy` | BSD-3-Clause | HiGHS LP solver, quadrature, curve fitting, Butterworth filter, t-test, Mann-Whitney |
| `SymPy` | BSD-3-Clause | Symbolic solve, calculus, Taylor series, matrix RREF |
| `NetworkX` | BSD-3-Clause | PageRank, articulation/bridges, bipartite matching, communities, max-flow |
| `PyTorch` | BSD-3-Clause | Tensor GEMM compute benchmark |
| `Pillow` | HPND (MIT-CMU) | Raster resize, color quantization, luminance histograms |
| `OpenCV` | Apache-2.0 | Canny edge density and Laplacian focus sharpness |
| `python-pptx` | MIT | `.pptx` presentation creation & inspection |
| `XlsxWriter` | BSD-2-Clause | `.xlsx` workbook generation |
| `lxml` | BSD-3-Clause | XXE-safe XPath querying & HTML table extraction |
| `pywebview` | BSD-3-Clause | Native desktop workbench window launcher |

No GPL-only dependencies are required by the core runtime.
