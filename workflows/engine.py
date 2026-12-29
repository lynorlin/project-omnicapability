"""Typed DAG Capability Composition & Workflow Engine (sequential, parallel, branching, bounded loops, checkpoints)."""

from __future__ import annotations

import concurrent.futures
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from core.runtime.engine import ExecutionResult, ToolRuntime


class WorkflowStep(BaseModel):
    id: str = Field(..., pattern=r"^[a-zA-Z0-9_-]+$")
    tool_id: str
    inputs: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list)
    when: str | None = None
    for_each: str | None = None
    max_iterations: int = Field(default=50, ge=1, le=500)
    on_error: Literal["fail", "skip"] = "fail"
    requires_approval: bool = False


class WorkflowSpec(BaseModel):
    workflow_id: str
    name: str
    description: str = ""
    steps: list[WorkflowStep]


@dataclass
class WorkflowRunResult:
    run_id: str
    workflow_id: str
    status: str  # "completed" | "failed" | "awaiting_approval"
    step_outputs: dict[str, Any] = field(default_factory=dict)
    step_statuses: dict[str, str] = field(default_factory=dict)
    error: str | None = None
    checkpoint_path: str | None = None


def _validate_ref_parts(parts: list[str], raw_expr: str) -> None:
    if not parts or any(not p or p.startswith("__") for p in parts):
        raise ValueError(f"Invalid or restricted workflow reference: {raw_expr!r}")


def _resolve_ref(
    expr: str,
    workflow_inputs: dict[str, Any],
    step_outputs: dict[str, Any],
    item: Any = None,
    step_statuses: dict[str, str] | None = None,
) -> Any:
    if expr == "$item":
        return item
    if expr.startswith("$item."):
        parts = expr[6:].split(".")
        _validate_ref_parts(parts, expr)
        if not isinstance(item, dict):
            return None
        cur: Any = item
        for part in parts:
            cur = cur.get(part) if isinstance(cur, dict) else None
        return cur
    if expr.startswith("$inputs."):
        parts = expr[8:].split(".")
        _validate_ref_parts(parts, expr)
        cur = workflow_inputs
        for part in parts:
            cur = cur.get(part) if isinstance(cur, dict) else None
        return cur
    if expr.startswith("$steps."):
        parts = expr[7:].split(".")
        _validate_ref_parts(parts, expr)
        if len(parts) == 2 and parts[1] == "status":
            return (step_statuses or {}).get(parts[0])
        if len(parts) >= 2 and parts[1] == "output":
            cur = step_outputs.get(parts[0])
            for part in parts[2:]:
                cur = cur.get(part) if isinstance(cur, dict) else None
            return cur
        raise ValueError(f"Invalid step reference '{expr}'; expected '$steps.<id>.output...' or '$steps.<id>.status'.")
    if expr.startswith("$"):
        raise ValueError(f"Unsupported workflow reference prefix: {expr!r}")
    return expr


def _resolve_value(
    val: Any,
    workflow_inputs: dict[str, Any],
    step_outputs: dict[str, Any],
    item: Any = None,
    step_statuses: dict[str, str] | None = None,
    _depth: int = 0,
) -> Any:
    if _depth > 32:
        raise ValueError("Workflow input nesting depth exceeds maximum limit (32).")
    if isinstance(val, str) and (val.startswith("$inputs.") or val.startswith("$steps.") or val.startswith("$item")):
        return _resolve_ref(val, workflow_inputs, step_outputs, item, step_statuses=step_statuses)
    if isinstance(val, str) and val.startswith("$") and val != "$item":
        if val in ("$inputs", "$steps"):
            raise ValueError(f"Incomplete workflow reference: {val!r}")
    if isinstance(val, dict):
        return {
            k: _resolve_value(v, workflow_inputs, step_outputs, item, step_statuses=step_statuses, _depth=_depth + 1)
            for k, v in val.items()
        }
    if isinstance(val, list):
        return [
            _resolve_value(v, workflow_inputs, step_outputs, item, step_statuses=step_statuses, _depth=_depth + 1)
            for v in val
        ]
    return val


def _eval_condition(
    expr: str | None,
    workflow_inputs: dict[str, Any],
    step_outputs: dict[str, Any],
    step_statuses: dict[str, str] | None = None,
) -> bool:
    """Safely evaluate structured predicates like '$steps.scan.output.count > 0' without Python eval()."""
    if not expr:
        return True
    cleaned = expr.strip()
    if cleaned.lower() == "true":
        return True
    if cleaned.lower() == "false":
        return False

    m = re.match(r"^\s*(\$[a-zA-Z0-9_.]+)\s*(==|!=|>=|<=|>|<)\s*(.+?)\s*$", cleaned)
    if not m:
        if re.match(r"^\$[a-zA-Z0-9_.]+$", cleaned):
            val = _resolve_ref(cleaned, workflow_inputs, step_outputs, step_statuses=step_statuses)
            return bool(val)
        raise ValueError(f"Invalid workflow condition syntax: {expr!r}")

    lhs_raw, op, rhs_raw = m.groups()
    lhs = _resolve_ref(lhs_raw, workflow_inputs, step_outputs, step_statuses=step_statuses)
    rhs_stripped = rhs_raw.strip()
    rhs_clean = rhs_stripped.strip("\"'")
    low = rhs_stripped.lower()
    if low == "true":
        rhs: Any = True
    elif low == "false":
        rhs = False
    elif low in ("null", "none"):
        rhs = None
    else:
        try:
            rhs = float(rhs_clean) if "." in rhs_clean else int(rhs_clean)
        except ValueError:
            rhs = rhs_clean

    if op == "==":
        return lhs == rhs
    if op == "!=":
        return lhs != rhs
    try:
        if op == ">":
            return lhs > rhs
        if op == "<":
            return lhs < rhs
        if op == ">=":
            return lhs >= rhs
        if op == "<=":
            return lhs <= rhs
    except TypeError:
        return False
    return False


class WorkflowEngine:
    """Validates and executes DAG workflows with parallel waves, branching, loops, and checkpoints."""

    def __init__(self, runtime: ToolRuntime, checkpoint_dir: Path | None = None):
        self.runtime = runtime
        self.checkpoint_dir = checkpoint_dir

    def validate_dag(self, spec: WorkflowSpec) -> list[list[WorkflowStep]]:
        """Topologically sort steps into parallelizable execution waves; raises ValueError on cycles."""
        if not spec.steps:
            raise ValueError("Workflow must contain at least one step.")
        by_id = {s.id: s for s in spec.steps}
        if len(by_id) != len(spec.steps):
            raise ValueError("Workflow contains duplicate step IDs.")

        in_degree = {s.id: 0 for s in spec.steps}
        dependents: dict[str, list[str]] = {s.id: [] for s in spec.steps}
        for s in spec.steps:
            for dep in s.depends_on:
                if dep not in by_id:
                    raise ValueError(f"Step '{s.id}' depends on unknown step '{dep}'.")
                in_degree[s.id] += 1
                dependents[dep].append(s.id)

        waves: list[list[WorkflowStep]] = []
        ready = [by_id[sid] for sid, deg in in_degree.items() if deg == 0]
        visited = 0
        while ready:
            waves.append(ready)
            next_ready: list[WorkflowStep] = []
            for s in ready:
                visited += 1
                for dep_id in dependents[s.id]:
                    in_degree[dep_id] -= 1
                    if in_degree[dep_id] == 0:
                        next_ready.append(by_id[dep_id])
            ready = next_ready

        if visited != len(spec.steps):
            raise ValueError("Workflow DAG contains a dependency cycle.")
        return waves

    def _run_step(
        self,
        step: WorkflowStep,
        workflow_inputs: dict[str, Any],
        step_outputs: dict[str, Any],
        approved_steps: set[str],
        step_statuses: dict[str, str] | None = None,
    ) -> tuple[str, str, Any, str | None]:
        if step.requires_approval and step.id not in approved_steps:
            return step.id, "awaiting_approval", None, f"Step '{step.id}' requires human approval."
        try:
            cond_ok = _eval_condition(step.when, workflow_inputs, step_outputs, step_statuses=step_statuses)
        except ValueError as exc:
            return step.id, "failed", None, str(exc)
        if not cond_ok:
            return step.id, "skipped", None, None

        try:
            if step.for_each:
                items = _resolve_value(step.for_each, workflow_inputs, step_outputs, step_statuses=step_statuses)
                if not isinstance(items, list):
                    return step.id, "failed", None, f"for_each target for '{step.id}' is not a list."
                if len(items) > step.max_iterations:
                    return (
                        step.id,
                        "failed",
                        None,
                        f"for_each count ({len(items)}) exceeds max_iterations ({step.max_iterations}).",
                    )
                results = []
                for item in items:
                    resolved_inputs = _resolve_value(
                        step.inputs, workflow_inputs, step_outputs, item=item, step_statuses=step_statuses
                    )
                    res: ExecutionResult = self.runtime.execute(step.tool_id, resolved_inputs)
                    if res.status != "success":
                        if step.on_error == "skip":
                            results.append({"error": res.error})
                            continue
                        return step.id, "failed", None, res.error
                    results.append(res.output)
                return step.id, "completed", {"items": results, "count": len(results)}, None

            resolved_inputs = _resolve_value(
                step.inputs, workflow_inputs, step_outputs, step_statuses=step_statuses
            )
        except ValueError as exc:
            return step.id, "failed", None, str(exc)

        res = self.runtime.execute(step.tool_id, resolved_inputs)
        if res.status != "success":
            if step.on_error == "skip":
                return step.id, "skipped_error", {"error": res.error}, None
            return step.id, "failed", None, res.error
        return step.id, "completed", res.output, None

    def run(
        self,
        spec: WorkflowSpec,
        inputs: dict[str, Any] | None = None,
        *,
        approved_steps: set[str] | None = None,
        max_workers: int = 4,
    ) -> WorkflowRunResult:
        run_id = uuid.uuid4().hex[:12]
        workflow_inputs = dict(inputs or {})
        approved = approved_steps or set()
        waves = self.validate_dag(spec)
        step_outputs: dict[str, Any] = {}
        step_statuses: dict[str, str] = {}

        for wave in waves:
            if len(wave) == 1:
                outcomes = [self._run_step(wave[0], workflow_inputs, step_outputs, approved, step_statuses)]
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_workers, len(wave))) as pool:
                    futures = [
                        pool.submit(
                            self._run_step, s, workflow_inputs, dict(step_outputs), approved, dict(step_statuses)
                        )
                        for s in wave
                    ]
                    outcomes = [f.result() for f in futures]

            for sid, status, output, err in outcomes:
                step_statuses[sid] = status
                if output is not None:
                    step_outputs[sid] = output
                if status == "awaiting_approval":
                    ckpt = self._save_checkpoint(run_id, spec.workflow_id, "awaiting_approval", step_statuses, step_outputs)
                    return WorkflowRunResult(
                        run_id=run_id,
                        workflow_id=spec.workflow_id,
                        status="awaiting_approval",
                        step_outputs=step_outputs,
                        step_statuses=step_statuses,
                        error=err,
                        checkpoint_path=ckpt,
                    )
                if status == "failed":
                    ckpt = self._save_checkpoint(run_id, spec.workflow_id, "failed", step_statuses, step_outputs)
                    return WorkflowRunResult(
                        run_id=run_id,
                        workflow_id=spec.workflow_id,
                        status="failed",
                        step_outputs=step_outputs,
                        step_statuses=step_statuses,
                        error=err,
                        checkpoint_path=ckpt,
                    )

        ckpt = self._save_checkpoint(run_id, spec.workflow_id, "completed", step_statuses, step_outputs)
        return WorkflowRunResult(
            run_id=run_id,
            workflow_id=spec.workflow_id,
            status="completed",
            step_outputs=step_outputs,
            step_statuses=step_statuses,
            checkpoint_path=ckpt,
        )

    def _save_checkpoint(
        self,
        run_id: str,
        workflow_id: str,
        status: str,
        step_statuses: dict[str, str],
        step_outputs: dict[str, Any],
    ) -> str | None:
        if not self.checkpoint_dir:
            return None
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        path = self.checkpoint_dir / f"{run_id}.json"
        payload = {
            "run_id": run_id,
            "workflow_id": workflow_id,
            "status": status,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "step_statuses": step_statuses,
            "step_outputs": step_outputs,
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return str(path)
