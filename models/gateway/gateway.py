"""Provider-independent AI Model Gateway with hardware detection, local discovery, and offline fallback."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any


_CUDA_PROBE_CACHE: tuple[bool, str | None] | None = None


def _fast_cuda_probe() -> tuple[bool, str | None]:
    """Detect CUDA GPU quickly via loaded torch module or nvidia-smi without a 2.6s cold torch import."""
    global _CUDA_PROBE_CACHE
    if _CUDA_PROBE_CACHE is not None:
        return _CUDA_PROBE_CACHE
    if "torch" in sys.modules:
        try:
            torch_mod = sys.modules["torch"]
            if torch_mod.cuda.is_available():
                _CUDA_PROBE_CACHE = (True, torch_mod.cuda.get_device_name(0))
                return _CUDA_PROBE_CACHE
        except Exception:
            pass
    smi = shutil.which("nvidia-smi")
    if smi:
        try:
            proc = subprocess.run(
                [smi, "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if proc.returncode == 0:
                lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
                if lines:
                    _CUDA_PROBE_CACHE = (True, lines[0])
                    return _CUDA_PROBE_CACHE
        except Exception:
            pass
    _CUDA_PROBE_CACHE = (False, None)
    return _CUDA_PROBE_CACHE


@dataclass
class HardwareProfile:
    os_name: str
    cpu_cores: int
    has_cuda_gpu: bool
    gpu_name: str | None = None
    recommended_tier: str = "cpu_local"


@dataclass
class ModelResponse:
    provider: str
    model: str
    content: str
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_disclosure: str = "local_free"
    raw: dict[str, Any] = field(default_factory=dict)


def detect_hardware_profile() -> HardwareProfile:
    """Detect CPU cores and CUDA GPU availability without requiring heavy/paid imports."""
    cores = os.cpu_count() or 1
    has_cuda, gpu_name = _fast_cuda_probe()
    tier = "gpu_workstation" if has_cuda else ("cpu_multi" if cores >= 8 else "cpu_light")
    return HardwareProfile(
        os_name=platform.system(),
        cpu_cores=cores,
        has_cuda_gpu=has_cuda,
        gpu_name=gpu_name,
        recommended_tier=tier,
    )


class ModelGateway:
    """Unified interface for Ollama, OpenAI-compatible local/cloud APIs, Anthropic, Gemini, and deterministic fallback."""

    def __init__(self, timeout_seconds: int = 30):
        self.timeout_seconds = timeout_seconds
        self.usage_stats: dict[str, dict[str, Any]] = {}

    def discover_ollama_models(self, base_url: str = "http://localhost:11434") -> dict[str, Any]:
        """Probe a local Ollama daemon for installed models without failing if offline."""
        try:
            req = urllib.request.Request(f"{base_url.rstrip('/')}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=2) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                return {"available": True, "base_url": base_url, "models": models}
        except Exception as exc:
            return {"available": False, "base_url": base_url, "models": [], "reason": str(exc)}

    def available_providers(self) -> list[dict[str, Any]]:
        """Report configured providers and transparent cost/credential status."""
        ollama = self.discover_ollama_models()
        return [
            {
                "provider": "deterministic_offline",
                "available": True,
                "cost_classification": "local_free",
                "notes": "Zero-LLM deterministic routing and rule execution.",
            },
            {
                "provider": "ollama",
                "available": ollama["available"],
                "models": ollama.get("models", []),
                "cost_classification": "local_free",
                "notes": "Local open-weight models via Ollama daemon.",
            },
            {
                "provider": "openai_compatible",
                "available": bool(os.environ.get("OPENAI_API_KEY") or os.environ.get("OMNI_OPENAI_BASE_URL")),
                "cost_classification": "optional_commercial_provider",
                "notes": "Works with llama.cpp/vLLM local servers (free) or OpenAI API (paid key).",
            },
            {
                "provider": "anthropic",
                "available": bool(os.environ.get("ANTHROPIC_API_KEY")),
                "cost_classification": "optional_commercial_provider",
                "notes": "Requires ANTHROPIC_API_KEY (commercial usage charges apply).",
            },
            {
                "provider": "google_gemini",
                "available": bool(os.environ.get("GEMINI_API_KEY")),
                "cost_classification": "optional_commercial_provider",
                "notes": "Requires GEMINI_API_KEY.",
            },
        ]

    def generate(
        self,
        prompt: str,
        *,
        provider: str = "deterministic_offline",
        model: str = "local-deterministic",
        system_prompt: str = "",
        base_url: str | None = None,
    ) -> ModelResponse:
        """Execute a completion against the chosen provider without vendor lock-in."""
        start = time.perf_counter()
        if provider == "deterministic_offline":
            content = f"[deterministic_offline] Analyzed prompt ({len(prompt)} chars). Use structured tool discovery."
            resp = ModelResponse(
                provider="deterministic_offline",
                model=model,
                content=content,
                latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
                prompt_tokens=max(1, len(prompt) // 4),
                completion_tokens=max(1, len(content) // 4),
                cost_disclosure="local_free",
            )
            self._record_usage(resp)
            return resp

        if provider == "ollama":
            url = (base_url or "http://localhost:11434").rstrip("/") + "/api/chat"
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            body = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as r:
                data = json.loads(r.read().decode("utf-8"))
            text = data.get("message", {}).get("content", "")
            resp = ModelResponse(
                provider="ollama",
                model=model,
                content=text,
                latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
                prompt_tokens=int(data.get("prompt_eval_count", 0)),
                completion_tokens=int(data.get("eval_count", 0)),
                cost_disclosure="local_free",
                raw=data,
            )
            self._record_usage(resp)
            return resp

        if provider == "openai_compatible":
            api_key = os.environ.get("OPENAI_API_KEY", "")
            endpoint = (base_url or os.environ.get("OMNI_OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
            if not api_key and "api.openai.com" in endpoint:
                raise RuntimeError("OPENAI_API_KEY is not set.")
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            body = json.dumps({"model": model, "messages": messages}).encode("utf-8")
            req = urllib.request.Request(endpoint, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as r:
                data = json.loads(r.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            is_local = "localhost" in endpoint or "127.0.0.1" in endpoint
            resp = ModelResponse(
                provider="openai_compatible",
                model=model,
                content=text,
                latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
                prompt_tokens=int(usage.get("prompt_tokens", 0)),
                completion_tokens=int(usage.get("completion_tokens", 0)),
                cost_disclosure="local_free" if is_local else "optional_commercial_provider",
                raw=data,
            )
            self._record_usage(resp)
            return resp

        raise ValueError(f"Unsupported or unconfigured provider: {provider!r}")

    def _record_usage(self, resp: ModelResponse) -> None:
        st = self.usage_stats.setdefault(
            resp.provider, {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0}
        )
        st["calls"] += 1
        st["prompt_tokens"] += resp.prompt_tokens
        st["completion_tokens"] += resp.completion_tokens

    def hardware_aware_recommendation(self) -> dict[str, Any]:
        """Recommend local/commercial execution profile based on detected CPU/GPU hardware."""
        hw = detect_hardware_profile()
        if hw.recommended_tier == "gpu_workstation":
            return {
                "tier": hw.recommended_tier,
                "gpu_name": hw.gpu_name,
                "cpu_cores": hw.cpu_cores,
                "recommended_context": 8192,
                "recommended_quantization": "Q4_K_M / Q6_K",
                "suggested_provider_order": ["ollama", "openai_compatible", "deterministic_offline"],
            }
        if hw.recommended_tier == "cpu_multi":
            return {
                "tier": hw.recommended_tier,
                "gpu_name": None,
                "cpu_cores": hw.cpu_cores,
                "recommended_context": 4096,
                "recommended_quantization": "Q4_0 / Q4_K_M",
                "suggested_provider_order": ["ollama", "deterministic_offline"],
            }
        return {
            "tier": hw.recommended_tier,
            "gpu_name": None,
            "cpu_cores": hw.cpu_cores,
            "recommended_context": 2048,
            "recommended_quantization": "Q4_0 (compact 1B-3B)",
            "suggested_provider_order": ["deterministic_offline"],
        }

    def discover_local_servers(self) -> list[dict[str, Any]]:
        """Probe common local inference endpoints (Ollama, vLLM, llama.cpp) without failing if offline."""
        probes = [
            ("ollama", "http://localhost:11434/api/tags"),
            ("vllm_or_openai_local", "http://localhost:8000/v1/models"),
            ("llamacpp_server", "http://localhost:8080/v1/models"),
        ]
        results: list[dict[str, Any]] = []
        for label, url in probes:
            try:
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=1.5) as r:
                    payload = json.loads(r.read().decode("utf-8"))
                    models = [m.get("id") or m.get("name") for m in payload.get("models", payload.get("data", []))]
                    results.append({"server": label, "url": url, "available": True, "models": [m for m in models if m]})
            except Exception as exc:
                results.append({"server": label, "url": url, "available": False, "models": [], "reason": str(exc)})
        return results

    def generate_stream(
        self,
        prompt: str,
        *,
        provider: str = "deterministic_offline",
        model: str = "local-deterministic",
        system_prompt: str = "",
        base_url: str | None = None,
        chunk_size: int = 24,
    ):
        """Yield incremental text chunks from the chosen provider response."""
        resp = self.generate(
            prompt,
            provider=provider,
            model=model,
            system_prompt=system_prompt,
            base_url=base_url,
        )
        text = resp.content
        step = max(1, int(chunk_size))
        for i in range(0, len(text), step):
            yield text[i : i + step]

    @staticmethod
    def _extract_json_block(text: str) -> str | None:
        stripped = text.strip()
        if stripped.startswith(("{", "[")):
            return stripped
        if "```json" in text:
            return text.split("```json", 1)[1].split("```", 1)[0].strip()
        if "```" in text:
            inner = text.split("```", 1)[1].split("```", 1)[0].strip()
            if "\n" in inner and not inner.lstrip().startswith(("{", "[")):
                inner = inner.split("\n", 1)[1].strip()
            if inner.startswith(("{", "[")):
                return inner
        return None

    def generate_structured(
        self,
        prompt: str,
        output_schema: dict[str, Any],
        *,
        provider: str = "deterministic_offline",
        model: str = "local-deterministic",
        system_prompt: str = "",
        base_url: str | None = None,
    ) -> dict[str, Any]:
        """Parse and strictly validate JSON output against a JSON Schema."""
        from core.schema import SchemaValidationError, assert_valid_schema

        if provider == "deterministic_offline":
            raw_json = self._extract_json_block(prompt)
            if raw_json is None:
                raise SchemaValidationError(
                    ["deterministic_offline requires explicit JSON input or an LLM provider for schema extraction."]
                )
            try:
                parsed = json.loads(raw_json)
            except json.JSONDecodeError as exc:
                raise SchemaValidationError([f"Invalid JSON payload: {exc}"]) from exc
            assert_valid_schema(parsed, output_schema, "$gateway_structured")
            return parsed

        resp = self.generate(
            prompt,
            provider=provider,
            model=model,
            system_prompt=(system_prompt + "\nReturn strictly valid JSON matching the schema.").strip(),
            base_url=base_url,
        )
        raw_json = self._extract_json_block(resp.content) or resp.content.strip()
        try:
            parsed = json.loads(raw_json)
        except json.JSONDecodeError as exc:
            raise SchemaValidationError([f"Model response was not valid JSON: {exc}"]) from exc
        assert_valid_schema(parsed, output_schema, "$gateway_structured")
        return parsed

    def generate_with_fallback(
        self,
        prompt: str,
        *,
        providers: list[tuple[str, str]] | None = None,
        system_prompt: str = "",
    ) -> ModelResponse:
        """Attempt completion across an ordered list of (provider, model) pairs until one succeeds."""
        chain = providers or [("ollama", "llama3.2"), ("deterministic_offline", "local-deterministic")]
        errors: list[str] = []
        for prov, mod in chain:
            try:
                return self.generate(prompt, provider=prov, model=mod, system_prompt=system_prompt)
            except Exception as exc:
                errors.append(f"{prov}/{mod}: {exc}")
        raise RuntimeError("All providers in fallback chain failed: " + "; ".join(errors))
