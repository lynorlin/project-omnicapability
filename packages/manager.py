"""Modular Capability Bundle Manager (lazy installation & subset exports from packages/bundles.yaml)."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from registry.store import CapabilityRegistry


@dataclass
class BundleResolution:
    bundle_id: str
    description: str
    departments: list[str]
    dependencies: list[str]
    missing_dependencies: list[str]
    tool_count: int
    verified_tool_count: int
    chain: list[str] = field(default_factory=list)


_PIP_TO_MODULE_ALIASES = {
    "pyyaml": "yaml",
    "pillow": "PIL",
    "opencv-python": "cv2",
    "python-pptx": "pptx",
    "python-docx": "docx",
    "scikit-learn": "sklearn",
    "beautifulsoup4": "bs4",
}


def _is_package_installed(pkg_name: str) -> bool:
    try:
        importlib.metadata.version(pkg_name)
        return True
    except importlib.metadata.PackageNotFoundError:
        mod_name = _PIP_TO_MODULE_ALIASES.get(pkg_name.lower(), pkg_name.replace("-", "_"))
        return importlib.util.find_spec(mod_name) is not None


class BundleManager:
    """Resolves inherited bundle definitions and exports minimal subsets without forcing full 50k installs."""

    def __init__(self, bundles_path: Path, registry: CapabilityRegistry):
        self.bundles_path = bundles_path
        self.registry = registry
        raw = yaml.safe_load(bundles_path.read_text(encoding="utf-8"))
        self.bundles: dict[str, dict[str, Any]] = raw.get("bundles", {})

    def list_bundles(self) -> list[str]:
        return list(self.bundles.keys())

    def resolve_bundle(self, bundle_id: str) -> BundleResolution:
        if bundle_id not in self.bundles:
            raise KeyError(f"Unknown bundle: {bundle_id!r}")

        chain: list[str] = []
        cur: str | None = bundle_id
        seen: set[str] = set()
        while cur:
            if cur in seen:
                raise ValueError(f"Cycle detected in bundle inheritance at {cur!r}")
            seen.add(cur)
            if cur not in self.bundles:
                raise KeyError(f"Extended bundle not found: {cur!r}")
            chain.append(cur)
            cur = self.bundles[cur].get("extends")
        chain.reverse()

        depts: list[str] = []
        deps: list[str] = []
        for bid in chain:
            b = self.bundles[bid]
            for d in b.get("departments", []):
                if d not in depts:
                    depts.append(d)
            for dep in b.get("dependencies", []):
                if dep not in deps:
                    deps.append(dep)

        missing = [d for d in deps if not _is_package_installed(d)]
        tools = [t for dept in depts for t in self.registry.list_tools(category=dept, limit=10000)]
        verified_count = sum(1 for t in tools if t.is_verified_countable())

        return BundleResolution(
            bundle_id=bundle_id,
            description=self.bundles[bundle_id].get("description", ""),
            departments=depts,
            dependencies=deps,
            missing_dependencies=missing,
            tool_count=len(tools),
            verified_tool_count=verified_count,
            chain=chain,
        )

    def export_bundle_manifest(self, bundle_id: str, output_path: Path) -> Path:
        resolved = self.resolve_bundle(bundle_id)
        tools = [
            t.model_dump(mode="json")
            for dept in resolved.departments
            for t in self.registry.list_tools(category=dept, limit=10000)
        ]
        payload = {
            "bundle_id": resolved.bundle_id,
            "description": resolved.description,
            "inheritance_chain": resolved.chain,
            "departments": resolved.departments,
            "dependencies": resolved.dependencies,
            "missing_dependencies": resolved.missing_dependencies,
            "tool_count": len(tools),
            "verified_tool_count": resolved.verified_tool_count,
            "tools": tools,
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return output_path
