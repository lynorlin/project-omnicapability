"""Multi-tool cross-verification and consensus orchestration coordinator."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

from core.runtime.engine import ToolRuntime


@dataclass
class CrossCheckResult:
    agreed: bool
    agreement_ratio: float
    selected_output: dict[str, Any] | None
    individual_statuses: dict[str, str]


class ReviewCoordinator:
    """Executes independent candidate tools on compatible inputs and checks output consistency."""

    def __init__(self, runtime: ToolRuntime):
        self.runtime = runtime

    def cross_verify(
        self,
        tool_ids: list[str],
        arguments: dict[str, Any],
        *,
        compare_key: str,
    ) -> CrossCheckResult:
        if not tool_ids:
            raise ValueError("tool_ids must not be empty.")
        if not str(compare_key).strip():
            raise ValueError("compare_key must not be blank.")
        outputs: dict[str, dict[str, Any]] = {}
        statuses: dict[str, str] = {}
        for tid in tool_ids:
            res = self.runtime.execute(tid, arguments)
            statuses[tid] = res.status
            if res.status == "success" and res.output is not None:
                outputs[tid] = res.output

        keyed_outputs = [out for out in outputs.values() if compare_key in out]
        if not keyed_outputs:
            return CrossCheckResult(agreed=False, agreement_ratio=0.0, selected_output=None, individual_statuses=statuses)

        # Counter preserves insertion order for deterministic majority/tie selection across processes
        counts = Counter(repr(out[compare_key]) for out in keyed_outputs)
        most_common_val, agree_count = counts.most_common(1)[0]
        ratio = round(agree_count / len(keyed_outputs), 4)
        chosen = next(out for out in keyed_outputs if repr(out[compare_key]) == most_common_val)
        return CrossCheckResult(
            agreed=agree_count == len(keyed_outputs) and len(keyed_outputs) == len(tool_ids),
            agreement_ratio=ratio,
            selected_output=chosen,
            individual_statuses=statuses,
        )
