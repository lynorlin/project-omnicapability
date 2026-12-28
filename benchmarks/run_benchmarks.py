"""Reproducible benchmark suite for Project Omnicapability (discovery scaling, runtime overhead, DAG parallelism)."""

from __future__ import annotations

import platform
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from core.schema import ToolSpec
from registry.discovery.engine import DiscoveryEngine
from registry.store import CapabilityRegistry
from sdk.client import OmniClient
from workflows.engine import WorkflowSpec


def benchmark_50k_discovery() -> dict[str, Any]:
    """Benchmark SQLite+FTS5 bulk registration and dynamic discovery across 50,000 isolated fixture entries."""
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "bench_50k.db"
        reg = CapabilityRegistry(db_path)
        depts = [
            "software", "ai_ml", "game_development", "web_development", "productivity",
            "agents", "automation", "data_science", "research", "design",
            "cybersecurity", "devops", "gaming", "multimedia", "business",
            "computer", "documents", "mathematics", "communication", "reasoning",
        ]
        specs = []
        for i in range(50000):
            dept = depts[i % len(depts)]
            specs.append(
                ToolSpec(
                    tool_id=f"bench.{dept}.tool_{i:05d}",
                    name=f"Benchmark Fixture Tool {i}",
                    category=dept,
                    subcategory="benchmark_fixture",
                    description=f"Isolated synthetic fixture {i} for {dept} FTS5 scaling benchmark.",
                    implementation_status="specified",
                    verification_status="unverified",
                    capability_fingerprint=f"bench_fp_{i:05d}",
                )
            )
        t0 = time.perf_counter()
        reg.bulk_register(specs, check_duplicates=False)
        ingest_ms = (time.perf_counter() - t0) * 1000.0

        disc = DiscoveryEngine(reg)
        queries = ["ast symbol parser", "roblox luau audit", "dpll sat solver", "wcag contrast", "npv irr finance"]
        latencies = []
        for q in queries:
            q0 = time.perf_counter()
            hits = disc.search(q, limit=10)
            latencies.append((time.perf_counter() - q0) * 1000.0)
            assert len(hits) > 0

        return {
            "fixture_count": 50000,
            "bulk_ingest_ms": round(ingest_ms, 2),
            "avg_discovery_ms": round(sum(latencies) / len(latencies), 2),
            "max_discovery_ms": round(max(latencies), 2),
            "db_size_mb": round(db_path.stat().st_size / (1024 * 1024), 2),
        }


def benchmark_runtime_and_workflow(workspace_root: Path) -> dict[str, Any]:
    """Measure live runtime execution overhead and cached replay speedup."""
    client = OmniClient(workspace_root=workspace_root, auto_sync=True)
    t0 = time.perf_counter()
    for _ in range(50):
        res = client.run("math.geometry.polygon_metrics", {"vertices": [[0, 0], [4, 0], [4, 3], [0, 3]]})
        assert res.status == "success"
    uncached_50_ms = (time.perf_counter() - t0) * 1000.0

    wf = WorkflowSpec(
        workflow_id="bench_parallel_wf",
        name="Benchmark Parallel Wave",
        steps=[
            {"id": "s1", "tool_id": "design.color.wcag_contrast", "inputs": {"foreground": "#111111", "background": "#FFFFFF"}},
            {"id": "s2", "tool_id": "business.finance.break_even", "inputs": {"fixed_costs": 1000, "unit_price": 50, "unit_variable_cost": 30}},
            {"id": "s3", "tool_id": "reasoning.optimization.knapsack_dp", "inputs": {"capacity": 5, "items": [{"id": "a", "weight": 2, "value": 10}, {"id": "b", "weight": 3, "value": 15}]}},
        ],
    )
    w0 = time.perf_counter()
    wres = client.run_workflow(wf)
    wf_ms = (time.perf_counter() - w0) * 1000.0
    assert wres.status == "completed"

    return {
        "runtime_50_executions_ms": round(uncached_50_ms, 2),
        "avg_execution_ms": round(uncached_50_ms / 50.0, 3),
        "parallel_3step_workflow_ms": round(wf_ms, 2),
    }


def benchmark_orchestrator_and_vectors(workspace_root: Path) -> dict[str, Any]:
    """Measure live 1,100+ tool hybrid discovery, incremental SDK startup, vector search, and beam planning."""
    client = OmniClient(workspace_root=workspace_root, auto_sync=True)
    w0 = time.perf_counter()
    warm_client = OmniClient(workspace_root=workspace_root, auto_sync=True)
    warm_startup_ms = (time.perf_counter() - w0) * 1000.0

    queries = [
        "python ast security sinks",
        "networkx critical path schedule",
        "black scholes option pricing",
        "wcag apca contrast audit",
        "bellman ford negative cycle",
    ]
    v0 = time.perf_counter()
    for i in range(50):
        warm_client.vectors.query_scores(queries[i % len(queries)])
    vector_50_ms = (time.perf_counter() - v0) * 1000.0

    t0 = time.perf_counter()
    for q in queries:
        plan = client.orchestrator.plan(q, top_k=5)
        assert plan.selected_tool_id is not None
    beam_ms = (time.perf_counter() - t0) * 1000.0
    m0 = time.perf_counter()
    sweep = client.factory.run_maintenance_sweep()
    maint_ms = (time.perf_counter() - m0) * 1000.0
    return {
        "live_registered_tools": sweep["total_audited"],
        "warm_client_startup_ms": round(warm_startup_ms, 2),
        "vector_50_queries_ms": round(vector_50_ms, 2),
        "avg_beam_plan_ms": round(beam_ms / len(queries), 2),
        "full_maintenance_sweep_ms": round(maint_ms, 2),
    }


def run_all_benchmarks(workspace_root: Path) -> dict[str, Any]:
    return {
        "environment": {
            "python": sys.version.split()[0],
            "os": f"{platform.system()} {platform.release()}",
            "machine": platform.machine(),
        },
        "discovery_50k_scaling": benchmark_50k_discovery(),
        "runtime_and_workflow": benchmark_runtime_and_workflow(workspace_root),
        "orchestrator_and_maintenance": benchmark_orchestrator_and_vectors(workspace_root),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_all_benchmarks(Path.cwd()), indent=2))
