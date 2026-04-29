from __future__ import annotations

from pathlib import Path
from typing import Callable

from src.agent.schemas import RefactorResult, ReviewReport


class RefactorError(RuntimeError):
    """Raised when refactor generation fails."""


class RefactorAgent:
    def __init__(
        self,
        prompt_dir: Path,
        llm_invoke: Callable[[str], str] | None = None,
    ) -> None:
        self._prompt_dir = prompt_dir
        self._llm_invoke = llm_invoke

    def generate_patch(self, source: str, report: ReviewReport) -> RefactorResult:
        try:
            system_prompt = self._load_prompt("system_prompt.txt")
            practices = self._load_prompt("best_practices_template.txt")
            prompt = self._build_prompt(system_prompt, practices, source, report)
            patch = self._call_llm(prompt)
            if not patch.strip():
                raise RefactorError("Refactor 结果为空。")
            return RefactorResult(patch=patch, notes=["patch generated"])
        except Exception as exc:
            if isinstance(exc, RefactorError):
                raise
            raise RefactorError(f"生成优化 Patch 失败: {exc}") from exc

    def _load_prompt(self, filename: str) -> str:
        path = self._prompt_dir / filename
        try:
            return path.read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise RefactorError(f"读取 Prompt 失败: {path}") from exc

    def _build_prompt(
        self,
        system_prompt: str,
        practices: str,
        source: str,
        report: ReviewReport,
    ) -> str:
        return (
            f"{system_prompt}\n\n"
            f"You are Refactor Agent.\n"
            f"Use retrieval-style grounding from best practices.\n\n"
            f"BEST_PRACTICES:\n{practices}\n\n"
            f"REVIEW_REPORT_JSON:\n{report.model_dump_json(indent=2)}\n\n"
            f"SOURCE_OR_DIFF:\n{source[:12000]}\n\n"
            "Return unified diff patch only."
        )

    def _call_llm(self, prompt: str) -> str:
        if self._llm_invoke:
            try:
                return self._llm_invoke(prompt)
            except Exception as exc:
                raise RefactorError(f"LLM 调用失败: {exc}") from exc
        return self._fallback_patch()

    def _fallback_patch(self) -> str:
        return (
            "--- a/sample.py\n"
            "+++ b/sample.py\n"
            "@@ -1,2 +1,5 @@\n"
            "-def calc(a, b):\n"
            "-    return a+b\n"
            "+def calc(a: float, b: float) -> float:\n"
            '+    """Refactored by SmartCode-Refactor-Agent."""\n'
            "+    if a is None or b is None:\n"
            '+        raise ValueError("a/b must not be None")\n'
            "+    return a + b\n"
        )
