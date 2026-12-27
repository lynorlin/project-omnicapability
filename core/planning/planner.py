"""Constraint-aware task planner translating objectives and discovered capabilities into WorkflowSpecs."""

from __future__ import annotations

import re
from typing import Any

from registry.discovery.engine import DiscoveryEngine
from workflows.engine import WorkflowSpec, WorkflowStep


class TaskPlanner:
    """Decomposes compound natural-language objectives into candidate WorkflowSpecs via dynamic discovery."""

    def __init__(self, discovery: DiscoveryEngine):
        self.discovery = discovery

    def decompose_clauses(self, objective: str) -> list[str]:
        parts = re.split(r"(?:\band then\b|\bthen\b|;|\n)+", objective, flags=re.IGNORECASE)
        return [p.strip(" .") for p in parts if p.strip(" .")]

    def build_workflow_plan(
        self,
        workflow_id: str,
        objective: str,
        *,
        verified_only: bool = True,
    ) -> WorkflowSpec:
        clauses = self.decompose_clauses(objective)
        if not clauses:
            raise ValueError("Objective must contain at least one actionable clause.")
        steps: list[WorkflowStep] = []
        prev_id: str | None = None
        for idx, clause in enumerate(clauses, start=1):
            hits = self.discovery.search(clause, limit=3, verified_only=verified_only)
            if not hits:
                raise LookupError(f"No verified tool discovered for clause: {clause!r}")
            step_id = f"step_{idx}"
            steps.append(
                WorkflowStep(
                    id=step_id,
                    tool_id=hits[0].spec.tool_id,
                    inputs={},
                    depends_on=[prev_id] if prev_id else [],
                )
            )
            prev_id = step_id
        return WorkflowSpec(
            workflow_id=workflow_id,
            name=f"Planned: {objective[:60]}",
            description=objective,
            steps=steps,
        )
