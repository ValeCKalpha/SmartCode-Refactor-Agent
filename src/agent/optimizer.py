from __future__ import annotations

from src.agent.refactor import RefactorAgent
from src.agent.schemas import ReviewReport

class Optimizer:
    """Backward-compatible wrapper around RefactorAgent."""

    def __init__(self, refactor_agent: RefactorAgent | None = None) -> None:
        self._refactor_agent = refactor_agent

    def optimize(self, review_result: str) -> str:
        if self._refactor_agent is None:
            return f"[Optimize] {review_result}"
        report = ReviewReport.model_validate_json(review_result)
        result = self._refactor_agent.generate_patch(source="", report=report)
        return result.patch
