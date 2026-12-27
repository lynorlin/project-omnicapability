"""Multi-tool cross-verification and consensus orchestration coordinator."""

from __future__ import annotations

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
        outputs: dict[str, dict[str, Any]] = {}
        statuses: dict[str, str] = {}
        for tid in tool_ids:
            res = self.runtime.execute(tid, arguments)
            statuses[tid] = res.status
            if res.status == "success" and res.output is not None:
                outputs[tid] = res.output

        if not outputs:
            return CrossCheckResult(agreed=False, agreement_ratio=0.0, selected_output=None, individual_statuses=statuses)

        values = [repr(out.get(compare_key)) for out in outputs.values()]
        most_common_val = max(set(values), key=values.count)
        agree_count = values.count(most_common_val)
        ratio = round(agree_count / len(outputs), 4)
        chosen = next(out for out in outputs.values() if repr(out.get(compare_key)) == most_common_val)
        return CrossCheckResult(
            agreed=agree_count == len(outputs),
            agreement_ratio=ratio,
            selected_output=chosen,
            individual_statuses=statuses,
        )
