"""Lightweight native desktop window launcher using pywebview + FastAPI Workbench."""

from __future__ import annotations

import threading
import time
import urllib.request
from pathlib import Path


def _wait_for_workbench(port: int, timeout_s: float = 5.0) -> bool:
    """Poll the local Workbench HTTP health endpoint until responsive or timeout."""
    deadline = time.perf_counter() + timeout_s
    url = f"http://127.0.0.1:{port}/api/stats"
    while time.perf_counter() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=0.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.05)
    return False


def launch_desktop(workspace_root: Path | None = None, port: int = 8421) -> None:
    """Boot the local FastAPI Workbench in a background thread and open a native desktop window."""
    if not (1 <= int(port) <= 65535):
        raise ValueError(f"port must be in 1..65535, got {port}")
    import uvicorn
    import webview  # type: ignore

    from apps.dashboard.server import create_app

    root = (workspace_root or Path.cwd()).resolve()
    app = create_app(root)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    _wait_for_workbench(port, timeout_s=6.0)

    webview.create_window(
        "Project Omnicapability — Workbench",
        f"http://127.0.0.1:{port}/",
        width=1280,
        height=840,
    )
    webview.start()
    server.should_exit = True


if __name__ == "__main__":
    launch_desktop()
