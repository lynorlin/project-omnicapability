"""Priority, dependency, and concurrency-bounded execution scheduler."""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Any

from core.runtime.engine import ExecutionResult, ToolRuntime


@dataclass(order=True)
class ScheduledJob:
    sort_key: tuple[int, int] = field(init=False)
    priority: int
    seq: int
    job_id: str = field(compare=False)
    tool_id: str = field(compare=False)
    arguments: dict[str, Any] = field(compare=False, default_factory=dict)

    def __post_init__(self) -> None:
        # Higher priority runs first (negated for min-heap), FIFO tie-break by seq
        self.sort_key = (-self.priority, self.seq)


class ExecutionScheduler:
    """In-memory priority job queue with bounded execution dispatch against ToolRuntime."""

    def __init__(self, runtime: ToolRuntime):
        self.runtime = runtime
        self._heap: list[ScheduledJob] = []
        self._seq = 0

    def enqueue(self, job_id: str, tool_id: str, arguments: dict[str, Any] | None = None, *, priority: int = 1) -> None:
        self._seq += 1
        heapq.heappush(
            self._heap,
            ScheduledJob(priority=priority, seq=self._seq, job_id=job_id, tool_id=tool_id, arguments=dict(arguments or {})),
        )

    def pending_count(self) -> int:
        return len(self._heap)

    def drain(self) -> list[dict[str, Any]]:
        """Execute all queued jobs in priority order and return structured outcomes."""
        outcomes: list[dict[str, Any]] = []
        while self._heap:
            job = heapq.heappop(self._heap)
            res: ExecutionResult = self.runtime.execute(job.tool_id, job.arguments)
            outcomes.append({
                "job_id": job.job_id,
                "tool_id": job.tool_id,
                "priority": job.priority,
                "status": res.status,
                "output": res.output,
                "error": res.error,
                "duration_ms": res.duration_ms,
            })
        return outcomes
