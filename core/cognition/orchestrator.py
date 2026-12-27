"""Cognitive Orchestration Engine: task classification, dynamic discovery, beam planning, DAG execution, and verification."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from core.orchestration.coordinator import CrossCheckResult, ReviewCoordinator
from core.planning.planner import TaskPlanner
from core.runtime.engine import ExecutionResult, ToolRuntime
from memory.store import MemoryStore
from models.gateway.gateway import ModelGateway
from registry.discovery.engine import DiscoveryEngine, DiscoveryMatch
from workflows.engine import WorkflowEngine, WorkflowRunResult


@dataclass
class OrchestrationPlan:
    objective: str
    complexity: str  # "simple" | "compound"
    candidate_tools: list[DiscoveryMatch]
    selected_tool_id: str | None
    rationale: str
    beam_candidates: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class OrchestrationOutcome:
    objective: str
    plan: OrchestrationPlan
    execution: ExecutionResult | None
    verified: bool
    evidence: list[str] = field(default_factory=list)


@dataclass
class CompoundOrchestrationOutcome:
    objective: str
    workflow_id: str
    workflow_result: WorkflowRunResult
    verified: bool
    evidence: list[str] = field(default_factory=list)


class CognitiveOrchestrator:
    """Adaptive problem-solving engine that discovers tools dynamically without flooding context."""

    def __init__(
        self,
        discovery: DiscoveryEngine,
        runtime: ToolRuntime,
        gateway: ModelGateway | None = None,
        memory: MemoryStore | None = None,
    ):
        self.discovery = discovery
        self.runtime = runtime
        self.gateway = gateway or ModelGateway()
        self.memory = memory
        self.planner = TaskPlanner(discovery)
        self.coordinator = ReviewCoordinator(runtime)

    def classify_complexity(self, objective: str) -> str:
        lower = objective.lower()
        compound_markers = (" and then ", " then ", " pipeline ", " workflow ", " followed by ", " multi-step ", ";")
        if any(m in lower for m in compound_markers) or len(objective.split()) > 25:
            return "compound"
        return "simple"

    def plan(self, objective: str, *, category_hint: str | None = None, top_k: int = 5) -> OrchestrationPlan:
        complexity = self.classify_complexity(objective)
        matches = self.discovery.search(
            objective,
            limit=max(top_k, 8),
            category=category_hint,
            verified_only=False,
        )
        beam_candidates: list[dict[str, Any]] = []
        for m in matches:
            beam_score = float(m.score)
            if m.spec.is_verified_countable():
                beam_score += 0.25
            if m.spec.cost_classification == "local_free":
                beam_score += 0.1
            beam_candidates.append(
                {
                    "tool_id": m.spec.tool_id,
                    "category": m.spec.category,
                    "discovery_score": m.score,
                    "beam_score": round(beam_score, 4),
                    "verified": m.spec.is_verified_countable(),
                }
            )
        beam_candidates.sort(key=lambda b: b["beam_score"], reverse=True)
        beam_candidates = beam_candidates[:top_k]

        selected = beam_candidates[0]["tool_id"] if beam_candidates else None
        rationale = (
            f"Discovered {len(matches)} candidate tools dynamically; beam top match '{selected}' "
            f"(beam_score={beam_candidates[0]['beam_score']})."
            if beam_candidates
            else "No matching tools discovered for objective."
        )
        return OrchestrationPlan(
            objective=objective,
            complexity=complexity,
            candidate_tools=matches[:top_k],
            selected_tool_id=selected,
            rationale=rationale,
            beam_candidates=beam_candidates,
        )

    def execute_objective(
        self,
        objective: str,
        arguments: dict[str, Any] | None = None,
        *,
        tool_id: str | None = None,
        category_hint: str | None = None,
        workspace_id: str = "default",
    ) -> OrchestrationOutcome:
        plan = self.plan(objective, category_hint=category_hint)
        chosen_id = tool_id or plan.selected_tool_id
        if not chosen_id:
            return OrchestrationOutcome(
                objective=objective,
                plan=plan,
                execution=None,
                verified=False,
                evidence=["No candidate tool found."],
            )

        res = self.runtime.execute(chosen_id, arguments or {})
        verified = res.status == "success" and res.output is not None
        evidence = [
            f"Selected tool: {chosen_id}",
            f"Status: {res.status}",
            f"Duration: {res.duration_ms} ms",
            f"Cost classification: {res.cost_classification}",
        ]
        if self.memory and verified:
            self.memory.put(
                workspace_id,
                "episodic",
                f"Executed {chosen_id} for objective '{objective}' -> status={res.status}",
                provenance="cognitive_orchestrator",
                tags=[chosen_id, "execution"],
            )
        return OrchestrationOutcome(
            objective=objective,
            plan=plan,
            execution=res,
            verified=verified,
            evidence=evidence,
        )

    def execute_compound_objective(
        self,
        objective: str,
        step_inputs: dict[str, dict[str, Any]] | None = None,
        *,
        workflow_id: str | None = None,
        workspace_id: str = "default",
        verified_only: bool = True,
        checkpoint_dir: Any = None,
    ) -> CompoundOrchestrationOutcome:
        """Decompose a multi-step objective into a WorkflowSpec, execute via WorkflowEngine, and record memory."""
        wf_id = workflow_id or f"compound_{abs(hash(objective)) % 1000000}"
        spec = self.planner.build_workflow_plan(wf_id, objective, verified_only=verified_only)
        if step_inputs:
            updated_steps = []
            for st in spec.steps:
                custom = step_inputs.get(st.id) or step_inputs.get(st.tool_id)
                if custom is not None:
                    updated_steps.append(st.model_copy(update={"inputs": custom}))
                else:
                    updated_steps.append(st)
            spec = spec.model_copy(update={"steps": updated_steps})

        engine = WorkflowEngine(self.runtime, checkpoint_dir=checkpoint_dir)
        wf_res = engine.run(spec, {})
        verified = wf_res.status == "completed"
        evidence = [
            f"Decomposed '{objective}' into {len(spec.steps)} step(s): {[s.tool_id for s in spec.steps]}",
            f"Workflow status: {wf_res.status}",
        ]
        if self.memory and verified:
            self.memory.put(
                workspace_id,
                "procedural",
                f"Workflow {wf_id} ({len(spec.steps)} steps) completed for '{objective}'",
                provenance="cognitive_orchestrator",
                tags=["workflow", wf_id],
            )
        return CompoundOrchestrationOutcome(
            objective=objective,
            workflow_id=wf_id,
            workflow_result=wf_res,
            verified=verified,
            evidence=evidence,
        )

    def cross_verify_candidates(
        self,
        objective: str,
        arguments: dict[str, Any],
        *,
        compare_key: str,
        tool_ids: list[str] | None = None,
        limit: int = 3,
    ) -> CrossCheckResult:
        """Cross-verify outputs across independent tools using ReviewCoordinator."""
        ids = tool_ids or [m.spec.tool_id for m in self.discovery.search(objective, limit=limit, verified_only=True)]
        return self.coordinator.cross_verify(ids, arguments, compare_key=compare_key)
