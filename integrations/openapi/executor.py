"""OpenAPI HTTP connector executor with strict network policy, timeout, and untrusted-content isolation."""

from __future__ import annotations

import ipaddress
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from core.schema import ToolSpec
from security.permissions import tag_untrusted_content


def _validate_target_url(base_url: str) -> None:
    parsed = urllib.parse.urlparse(base_url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported URL scheme in base_url: {base_url!r}")
    if parsed.username or parsed.password:
        raise ValueError("Embedded URL credentials in base_url are prohibited.")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError(f"Missing hostname in base_url: {base_url!r}")
    # Block link-local cloud metadata services (169.254.0.0/16, fe80::/10) while keeping local loopback tests allowed
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_multicast:
            raise ValueError(f"Link-local or multicast host '{host}' is blocked by connector SSRF policy.")
    except ValueError as exc:
        if "blocked" in str(exc):
            raise


def invoke_connector(
    *,
    _spec: ToolSpec | None = None,
    base_url: str | None = None,
    method: str | None = None,
    path: str | None = None,
    headers: dict[str, str] | None = None,
    body: Any = None,
    timeout_seconds: int = 15,
    **params: Any,
) -> dict[str, Any]:
    """Execute an OpenAPI-derived HTTP connector and wrap external payload as untrusted content."""
    net_req = _spec.network_requirements if _spec else {}
    resolved_base = (base_url or net_req.get("base_url") or "").rstrip("/")
    resolved_method = (method or net_req.get("method") or "GET").upper()
    resolved_path = path or net_req.get("path") or "/"

    if not resolved_base:
        raise ValueError("Connector has no configured base_url in network_requirements or arguments.")
    _validate_target_url(resolved_base)
    if ".." in urllib.parse.unquote(resolved_path).split("/"):
        raise ValueError(f"Path traversal segment in connector path is not allowed: {resolved_path!r}")

    remaining_query: dict[str, Any] = {}
    for k, v in params.items():
        placeholder = "{" + k + "}"
        if placeholder in resolved_path:
            resolved_path = resolved_path.replace(placeholder, urllib.parse.quote(str(v), safe=""))
        else:
            remaining_query[k] = v

    url = f"{resolved_base}{resolved_path}"
    if remaining_query:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(remaining_query)

    req_headers = {"Accept": "application/json"}
    if headers:
        req_headers.update({str(k): str(v) for k, v in headers.items()})

    data_bytes: bytes | None = None
    if body is not None:
        req_headers.setdefault("Content-Type", "application/json")
        data_bytes = json.dumps(body).encode("utf-8") if isinstance(body, (dict, list)) else str(body).encode("utf-8")

    req = urllib.request.Request(url, data=data_bytes, headers=req_headers, method=resolved_method)
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            raw_text = resp.read(1_048_576).decode("utf-8", errors="replace")
            try:
                parsed: Any = json.loads(raw_text)
            except json.JSONDecodeError:
                parsed = raw_text
            return {
                "status_code": resp.status,
                "body": tag_untrusted_content(url, parsed),
            }
    except urllib.error.HTTPError as exc:
        err_text = exc.read(65_536).decode("utf-8", errors="replace")
        return {
            "status_code": exc.code,
            "body": tag_untrusted_content(url, {"http_error": exc.reason, "detail": err_text}),
        }
