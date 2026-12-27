"""Lightweight native desktop window launcher using pywebview + FastAPI Workbench."""

from __future__ import annotations

import threading
import time
from pathlib import Path


def launch_desktop(workspace_root: Path | None = None, port: int = 8421) -> None:
    """Boot the local FastAPI Workbench in a background thread and open a native desktop window."""
    import uvicorn
    import webview  # type: ignore

    from apps.dashboard.server import create_app

    root = (workspace_root or Path.cwd()).resolve()
    app = create_app(root)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    time.sleep(0.6)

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
