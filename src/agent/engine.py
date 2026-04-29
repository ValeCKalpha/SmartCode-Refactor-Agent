from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import TypedDict

from src.agent.refactor import RefactorAgent
from src.agent.reviewer import Reviewer
from src.agent.schemas import RefactorResult, ReviewReport

try:
    from langgraph.graph import END, START, StateGraph
except ModuleNotFoundError:  # pragma: no cover - fallback for minimal env
    END = "END"
    START = "START"
    StateGraph = None


class EngineState(TypedDict):
    source: str
    report: ReviewReport | None
    patch: str


class EngineError(RuntimeError):
    """Raised when pipeline execution fails."""


class RefactorEngine:
    def __init__(self, prompt_dir: Path) -> None:
        self._reviewer = Reviewer(prompt_dir=prompt_dir)
        self._refactor = RefactorAgent(prompt_dir=prompt_dir)
        self._graph = self._build_graph() if StateGraph is not None else None

    def _build_graph(self):
        if StateGraph is None:
            raise EngineError("LangGraph 未安装。")
        graph = StateGraph(EngineState)
        graph.add_node("review", self._review_node)
        graph.add_node("refactor", self._refactor_node)
        graph.add_edge(START, "review")
        graph.add_edge("review", "refactor")
        graph.add_edge("refactor", END)
        return graph.compile()

    def _review_node(self, state: EngineState) -> EngineState:
        report = self._reviewer.review_diff(state["source"])
        state["report"] = report
        return state

    def _refactor_node(self, state: EngineState) -> EngineState:
        report = state.get("report")
        if report is None:
            raise EngineError("Review 结果缺失，无法执行 Refactor。")
        result: RefactorResult = self._refactor.generate_patch(state["source"], report)
        state["patch"] = result.patch
        return state

    def run(self, source: str) -> tuple[ReviewReport, str]:
        if not source.strip():
            raise EngineError("输入源码或 Diff 为空。")
        try:
            init: EngineState = {"source": source, "report": None, "patch": ""}
            if self._graph is None:
                reviewed = self._review_node(init)
                final_state = self._refactor_node(reviewed)
            else:
                final_state = self._graph.invoke(init)
            report = final_state.get("report")
            patch = final_state.get("patch", "")
            if report is None or not patch:
                raise EngineError("管道未返回完整结果。")
            return report, patch
        except Exception as exc:
            if isinstance(exc, EngineError):
                raise
            raise EngineError(f"执行管道失败: {exc}") from exc

    def stream(self, source: str) -> Generator[dict[str, str], None, None]:
        if not source.strip():
            raise EngineError("输入源码或 Diff 为空。")
        try:
            init: EngineState = {"source": source, "report": None, "patch": ""}
            if self._graph is None:
                self._review_node(init)
                yield {"stage": "review", "message": "review completed"}
                self._refactor_node(init)
                yield {"stage": "refactor", "message": "patch generated"}
            else:
                for chunk in self._graph.stream(init):
                    if "review" in chunk:
                        yield {"stage": "review", "message": "review completed"}
                    if "refactor" in chunk:
                        yield {"stage": "refactor", "message": "patch generated"}
        except Exception as exc:
            raise EngineError(f"流式执行失败: {exc}") from exc
