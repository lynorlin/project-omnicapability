"""High-level Python SDK (OmniClient) unifying registry, discovery, runtime, workflows, memory, and factory."""

from __future__ import annotations

import hashlib
import importlib
import json
import pkgutil
from pathlib import Path
from typing import Any

from core.cognition.orchestrator import CognitiveOrchestrator
from core.runtime.engine import ExecutionResult, GLOBAL_TOOL_HANDLERS, ToolRuntime
from factory.pipeline import ToolFactory
from integrations.graphql.importer import GraphQLImporter
from integrations.mcp.server import OmniMCPServer
from integrations.openapi.importer import OpenAPIImporter
from learning.feedback import OperationalLearningStore
from memory.store import MemoryStore
from models.gateway.gateway import ModelGateway
from observability.telemetry import TelemetryStore
from registry.discovery.engine import DiscoveryEngine, DiscoveryMatch
from registry.discovery.vectors import DenseVectorIndex
from registry.store import CapabilityRegistry
from security.permissions import AuditLogger, PermissionPolicy
from workflows.engine import WorkflowEngine, WorkflowRunResult, WorkflowSpec

DEFAULT_CAPABILITY_MODULES = (
    "capabilities.software.tools",
    "capabilities.software.tools_ext",
    "capabilities.software.tools_lang",
    "capabilities.software.tools_phase3",
    "capabilities.software.tools_phase4",
    "capabilities.software.tools_phase5",
    "capabilities.software.tools_phase6",
    "capabilities.software.tools_phase7",
    "capabilities.software.tools_phase8",
    "capabilities.software.tools_phase9",
    "capabilities.software.tools_phase10",
    "capabilities.software.tools_phase11",
    "capabilities.ai_ml.tools",
    "capabilities.ai_ml.tools_ext",
    "capabilities.ai_ml.tools_torch",
    "capabilities.ai_ml.tools_phase3",
    "capabilities.ai_ml.tools_phase4",
    "capabilities.ai_ml.tools_phase5",
    "capabilities.ai_ml.tools_phase6",
    "capabilities.ai_ml.tools_phase7",
    "capabilities.ai_ml.tools_phase8",
    "capabilities.ai_ml.tools_phase9",
    "capabilities.ai_ml.tools_phase10",
    "capabilities.ai_ml.tools_phase11",
    "capabilities.game_development.tools",
    "capabilities.game_development.tools_ext",
    "capabilities.game_development.tools_ext2",
    "capabilities.game_development.tools_phase3",
    "capabilities.game_development.tools_phase4",
    "capabilities.game_development.tools_phase5",
    "capabilities.game_development.tools_phase6",
    "capabilities.game_development.tools_phase7",
    "capabilities.game_development.tools_phase8",
    "capabilities.game_development.tools_phase9",
    "capabilities.game_development.tools_phase10",
    "capabilities.game_development.tools_phase11",
    "capabilities.web_development.tools",
    "capabilities.web_development.tools_ext",
    "capabilities.web_development.tools_ext2",
    "capabilities.web_development.tools_phase3",
    "capabilities.web_development.tools_phase4",
    "capabilities.web_development.tools_phase5",
    "capabilities.web_development.tools_phase6",
    "capabilities.web_development.tools_phase7",
    "capabilities.web_development.tools_phase8",
    "capabilities.web_development.tools_phase9",
    "capabilities.web_development.tools_phase10",
    "capabilities.web_development.tools_phase11",
    "capabilities.productivity.tools",
    "capabilities.productivity.tools_ext",
    "capabilities.productivity.tools_ext2",
    "capabilities.productivity.tools_phase3",
    "capabilities.productivity.tools_phase4",
    "capabilities.productivity.tools_phase5",
    "capabilities.productivity.tools_phase6",
    "capabilities.productivity.tools_phase7",
    "capabilities.productivity.tools_phase8",
    "capabilities.productivity.tools_phase9",
    "capabilities.productivity.tools_phase10",
    "capabilities.productivity.tools_phase11",
    "capabilities.agents.tools",
    "capabilities.agents.tools_ext",
    "capabilities.agents.tools_ext2",
    "capabilities.agents.tools_phase4",
    "capabilities.agents.tools_phase5",
    "capabilities.agents.tools_phase6",
    "capabilities.agents.tools_phase7",
    "capabilities.agents.tools_phase8",
    "capabilities.agents.tools_phase9",
    "capabilities.agents.tools_phase10",
    "capabilities.agents.tools_phase11",
    "capabilities.automation.tools",
    "capabilities.automation.tools_ext",
    "capabilities.automation.tools_ext2",
    "capabilities.automation.tools_phase4",
    "capabilities.automation.tools_phase5",
    "capabilities.automation.tools_phase6",
    "capabilities.automation.tools_phase7",
    "capabilities.automation.tools_phase8",
    "capabilities.automation.tools_phase9",
    "capabilities.automation.tools_phase10",
    "capabilities.automation.tools_phase11",
    "capabilities.data_science.tools",
    "capabilities.data_science.tools_ext",
    "capabilities.data_science.tools_sqlite",
    "capabilities.data_science.tools_phase3",
    "capabilities.data_science.tools_phase4",
    "capabilities.data_science.tools_phase5",
    "capabilities.data_science.tools_phase6",
    "capabilities.data_science.tools_phase7",
    "capabilities.data_science.tools_phase8",
    "capabilities.data_science.tools_phase9",
    "capabilities.data_science.tools_phase10",
    "capabilities.data_science.tools_phase11",
    "capabilities.research.tools",
    "capabilities.research.tools_ext",
    "capabilities.research.tools_ext2",
    "capabilities.research.tools_phase4",
    "capabilities.research.tools_phase5",
    "capabilities.research.tools_phase6",
    "capabilities.research.tools_phase7",
    "capabilities.research.tools_phase8",
    "capabilities.research.tools_phase9",
    "capabilities.research.tools_phase10",
    "capabilities.research.tools_phase11",
    "capabilities.design.tools",
    "capabilities.design.tools_ext",
    "capabilities.design.tools_ext2",
    "capabilities.design.tools_phase4",
    "capabilities.design.tools_phase5",
    "capabilities.design.tools_phase6",
    "capabilities.design.tools_phase7",
    "capabilities.design.tools_phase8",
    "capabilities.design.tools_phase9",
    "capabilities.design.tools_phase10",
    "capabilities.design.tools_phase11",
    "capabilities.cybersecurity.tools",
    "capabilities.cybersecurity.tools_ext",
    "capabilities.cybersecurity.tools_ext2",
    "capabilities.cybersecurity.tools_phase3",
    "capabilities.cybersecurity.tools_phase4",
    "capabilities.cybersecurity.tools_phase5",
    "capabilities.cybersecurity.tools_phase6",
    "capabilities.cybersecurity.tools_phase7",
    "capabilities.cybersecurity.tools_phase8",
    "capabilities.cybersecurity.tools_phase9",
    "capabilities.cybersecurity.tools_phase10",
    "capabilities.cybersecurity.tools_phase11",
    "capabilities.devops.tools",
    "capabilities.devops.tools_ext",
    "capabilities.devops.tools_ext2",
    "capabilities.devops.tools_phase3",
    "capabilities.devops.tools_phase4",
    "capabilities.devops.tools_phase5",
    "capabilities.devops.tools_phase6",
    "capabilities.devops.tools_phase7",
    "capabilities.devops.tools_phase8",
    "capabilities.devops.tools_phase9",
    "capabilities.devops.tools_phase10",
    "capabilities.devops.tools_phase11",
    "capabilities.gaming.tools",
    "capabilities.gaming.tools_ext",
    "capabilities.gaming.tools_ext2",
    "capabilities.gaming.tools_phase4",
    "capabilities.gaming.tools_phase5",
    "capabilities.gaming.tools_phase6",
    "capabilities.gaming.tools_phase7",
    "capabilities.gaming.tools_phase8",
    "capabilities.gaming.tools_phase9",
    "capabilities.gaming.tools_phase10",
    "capabilities.gaming.tools_phase11",
    "capabilities.multimedia.tools",
    "capabilities.multimedia.tools_ext",
    "capabilities.multimedia.tools_ext2",
    "capabilities.multimedia.tools_phase4",
    "capabilities.multimedia.tools_phase5",
    "capabilities.multimedia.tools_phase6",
    "capabilities.multimedia.tools_phase7",
    "capabilities.multimedia.tools_phase8",
    "capabilities.multimedia.tools_phase9",
    "capabilities.multimedia.tools_phase10",
    "capabilities.multimedia.tools_phase11",
    "capabilities.business.tools",
    "capabilities.business.tools_ext",
    "capabilities.business.tools_ext2",
    "capabilities.business.tools_phase3",
    "capabilities.business.tools_phase4",
    "capabilities.business.tools_phase5",
    "capabilities.business.tools_phase6",
    "capabilities.business.tools_phase7",
    "capabilities.business.tools_phase8",
    "capabilities.business.tools_phase9",
    "capabilities.business.tools_phase10",
    "capabilities.business.tools_phase11",
    "capabilities.computer.tools",
    "capabilities.computer.tools_ext",
    "capabilities.computer.tools_ext2",
    "capabilities.computer.tools_phase4",
    "capabilities.computer.tools_phase5",
    "capabilities.computer.tools_phase6",
    "capabilities.computer.tools_phase7",
    "capabilities.computer.tools_phase8",
    "capabilities.computer.tools_phase9",
    "capabilities.computer.tools_phase10",
    "capabilities.computer.tools_phase11",
    "capabilities.documents.tools",
    "capabilities.documents.tools_ext",
    "capabilities.documents.tools_office",
    "capabilities.documents.tools_phase3",
    "capabilities.documents.tools_phase4",
    "capabilities.documents.tools_phase5",
    "capabilities.documents.tools_phase6",
    "capabilities.documents.tools_phase7",
    "capabilities.documents.tools_phase8",
    "capabilities.documents.tools_phase9",
    "capabilities.documents.tools_phase10",
    "capabilities.documents.tools_phase11",
    "capabilities.mathematics.tools",
    "capabilities.mathematics.tools_ext",
    "capabilities.mathematics.tools_scipy",
    "capabilities.mathematics.tools_phase3",
    "capabilities.mathematics.tools_phase4",
    "capabilities.mathematics.tools_phase5",
    "capabilities.mathematics.tools_phase6",
    "capabilities.mathematics.tools_phase7",
    "capabilities.mathematics.tools_phase8",
    "capabilities.mathematics.tools_phase9",
    "capabilities.mathematics.tools_phase10",
    "capabilities.mathematics.tools_phase11",
    "capabilities.communication.tools",
    "capabilities.communication.tools_ext",
    "capabilities.communication.tools_ext2",
    "capabilities.communication.tools_phase4",
    "capabilities.communication.tools_phase5",
    "capabilities.communication.tools_phase6",
    "capabilities.communication.tools_phase7",
    "capabilities.communication.tools_phase8",
    "capabilities.communication.tools_phase9",
    "capabilities.communication.tools_phase10",
    "capabilities.communication.tools_phase11",
    "capabilities.reasoning.tools",
    "capabilities.reasoning.tools_ext",
    "capabilities.reasoning.tools_graph",
    "capabilities.reasoning.tools_phase3",
    "capabilities.reasoning.tools_phase4",
    "capabilities.reasoning.tools_phase5",
    "capabilities.reasoning.tools_phase6",
    "capabilities.reasoning.tools_phase7",
    "capabilities.reasoning.tools_phase8",
    "capabilities.reasoning.tools_phase9",
    "capabilities.reasoning.tools_phase10",
    "capabilities.reasoning.tools_phase11",
)


def load_all_builtin_capabilities() -> int:
    """Import all built-in department capability modules so their handlers & specs are registered."""
    loaded = 0
    for mod_path in DEFAULT_CAPABILITY_MODULES:
        try:
            importlib.import_module(mod_path)
            loaded += 1
        except ImportError:
            continue
    return loaded


class OmniClient:
    """Main entrypoint for programmatic human and AI agent usage of Project Omnicapability."""

    def __init__(
        self,
        workspace_root: Path | None = None,
        *,
        policy: PermissionPolicy | None = None,
        auto_sync: bool = True,
    ):
        self.root = (workspace_root or Path.cwd()).resolve()
        self.state_dir = self.root / ".omni"
        self.state_dir.mkdir(parents=True, exist_ok=True)

        self.registry = CapabilityRegistry(self.state_dir / "omni_registry.db")
        self.telemetry = TelemetryStore(self.state_dir / "omni_telemetry.db")
        self.audit_logger = AuditLogger(self.state_dir / "audit.jsonl")
        self.memory = MemoryStore(self.state_dir / "omni_memory.db")
        self.learning = OperationalLearningStore(self.state_dir / "omni_learning.db")
        self.vectors = DenseVectorIndex(self.state_dir / "omni_vectors.db")
        self.policy = policy or PermissionPolicy.permissive_local(self.root)
        self.runtime = ToolRuntime(
            self.registry,
            policy=self.policy,
            telemetry=self.telemetry,
            audit_logger=self.audit_logger,
        )
        self.discovery = DiscoveryEngine(
            self.registry, telemetry=self.telemetry, learning=self.learning, vector_index=self.vectors
        )
        self.workflows = WorkflowEngine(self.runtime, checkpoint_dir=self.state_dir / "checkpoints")
        self.gateway = ModelGateway()
        self.orchestrator = CognitiveOrchestrator(
            self.discovery, self.runtime, gateway=self.gateway, memory=self.memory
        )
        self.factory = ToolFactory(self.registry, self.root / "factory" / "staging")
        self.openapi = OpenAPIImporter()
        self.graphql = GraphQLImporter()
        self.mcp = OmniMCPServer(
            self.registry,
            self.discovery,
            self.runtime,
            taxonomy_path=self.root / "registry" / "taxonomy" / "departments.yaml",
        )

        if auto_sync:
            self.sync_builtin_tools()

    def _capabilities_code_digest(self) -> str:
        """Compute a fast stat-based digest over capabilities/*.py modules for incremental startup sync."""
        cap_root = Path(__file__).resolve().parent.parent / "capabilities"
        h = hashlib.sha256()
        h.update(f"modules={len(DEFAULT_CAPABILITY_MODULES)}".encode("utf-8"))
        if cap_root.exists():
            for p in sorted(cap_root.rglob("*.py")):
                try:
                    st = p.stat()
                    h.update(f"{p.relative_to(cap_root)}:{st.st_mtime_ns}:{st.st_size};".encode("utf-8"))
                except OSError:
                    continue
        return h.hexdigest()

    def sync_builtin_tools(self, *, force: bool = False) -> dict[str, Any]:
        """Load built-in capability modules and register them into the SQLite+FTS5 registry."""
        digest_file = self.state_dir / ".sync_digest.json"
        cur_digest = self._capabilities_code_digest()
        if not force and digest_file.exists():
            try:
                saved = json.loads(digest_file.read_text(encoding="utf-8"))
                if (
                    saved.get("digest") == cur_digest
                    and int(saved.get("registry_count", 0)) > 0
                    and self.registry.count() >= int(saved["registry_count"])
                    and self.vectors.count() >= int(saved["registry_count"])
                ):
                    return {
                        "skipped_unchanged": True,
                        "registered": 0,
                        "total_tools": self.registry.count(),
                    }
            except Exception:
                pass

        load_all_builtin_capabilities()
        specs = GLOBAL_TOOL_HANDLERS.all_specs()
        res = self.registry.bulk_register(specs, check_duplicates=True)
        self.vectors.sync_specs(self.registry.list_tools(limit=100000))
        try:
            digest_file.write_text(
                json.dumps({"digest": cur_digest, "registry_count": len(specs)}),
                encoding="utf-8",
            )
        except OSError:
            pass
        return res

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        category: str | None = None,
        verified_only: bool = False,
    ) -> list[DiscoveryMatch]:
        return self.discovery.search(query, limit=limit, category=category, verified_only=verified_only)

    def run(
        self,
        tool_id: str,
        arguments: dict[str, Any] | None = None,
        *,
        policy_override: PermissionPolicy | None = None,
        idempotency_key: str | None = None,
        force_subprocess: bool = False,
    ) -> ExecutionResult:
        return self.runtime.execute(
            tool_id,
            arguments or {},
            policy_override=policy_override,
            idempotency_key=idempotency_key,
            force_subprocess=force_subprocess,
        )

    def run_workflow(
        self,
        spec: WorkflowSpec,
        inputs: dict[str, Any] | None = None,
        *,
        approved_steps: set[str] | None = None,
    ) -> WorkflowRunResult:
        return self.workflows.run(spec, inputs or {}, approved_steps=approved_steps)

    def stats(self) -> dict[str, Any]:
        return self.registry.stats()
