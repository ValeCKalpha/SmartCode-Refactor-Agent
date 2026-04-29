from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from src.agent.schemas import ReviewIssue, ReviewReport


class ReviewerError(RuntimeError):
    """Raised when reviewer processing fails."""


class Reviewer:
    def __init__(
        self,
        prompt_dir: Path,
        llm_invoke: Callable[[str], str] | None = None,
    ) -> None:
        self._prompt_dir = prompt_dir
        self._llm_invoke = llm_invoke

    def review_path(self, path: Path) -> ReviewReport:
        try:
            if not path.exists():
                raise FileNotFoundError(f"路径不存在: {path}")
            if path.is_file():
                content = path.read_text(encoding="utf-8")
                payload = f"FILE: {path.name}\n{content}"
            else:
                py_files = list(path.rglob("*.py"))[:20]
                combined: list[str] = []
                for file_path in py_files:
                    text = file_path.read_text(encoding="utf-8")
                    combined.append(f"FILE: {file_path}\n{text[:2000]}")
                payload = "\n\n".join(combined) or "EMPTY_SOURCE"
            return self.review_diff(payload)
        except OSError as exc:
            raise ReviewerError(f"读取代码失败: {exc}") from exc

    def review_diff(self, parsed_diff: str) -> ReviewReport:
        try:
            prompt = self._load_prompt("reviewer_prompt.txt")
            system = self._load_prompt("system_prompt.txt")
            user_input = f"{system}\n\n{prompt}\n\nINPUT:\n{parsed_diff[:8000]}"
            raw = self._call_llm(user_input)
            return self._parse_or_fallback(raw, parsed_diff)
        except Exception as exc:
            if isinstance(exc, ReviewerError):
                raise
            raise ReviewerError(f"审查流程失败: {exc}") from exc

    def _load_prompt(self, filename: str) -> str:
        prompt_path = self._prompt_dir / filename
        try:
            return prompt_path.read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise ReviewerError(f"读取 Prompt 失败: {prompt_path}") from exc

    def _call_llm(self, text: str) -> str:
        if not self._llm_invoke:
            return self._heuristic_review_json(text)
        try:
            return self._llm_invoke(text)
        except Exception as exc:
            raise ReviewerError(f"LLM 调用失败: {exc}") from exc

    def _parse_or_fallback(self, raw: str, parsed_diff: str) -> ReviewReport:
        try:
            data = json.loads(raw)
            return ReviewReport.model_validate(data)
        except Exception:
            return self._heuristic_report(parsed_diff)

    def _heuristic_review_json(self, text: str) -> str:
        report = self._heuristic_report(text)
        return report.model_dump_json()

    def _heuristic_report(self, text: str) -> ReviewReport:
        issues: list[ReviewIssue] = []
        lowered = text.lower()
        if "except:" in lowered:
            issues.append(
                ReviewIssue(
                    issue_type="maintainability",
                    severity="high",
                    location="unknown",
                    reason="检测到裸 except，可能吞掉关键异常。",
                    suggestion="改为 except Exception as e 并记录上下文日志。",
                )
            )
        if "eval(" in lowered:
            issues.append(
                ReviewIssue(
                    issue_type="security",
                    severity="critical",
                    location="unknown",
                    reason="检测到 eval，可能导致代码注入风险。",
                    suggestion="使用安全解析方案替代 eval。",
                )
            )
        if not issues:
            issues.append(
                ReviewIssue(
                    issue_type="style",
                    severity="low",
                    location="global",
                    reason="未发现显著问题，建议做可读性微调。",
                    suggestion="补充类型注解与关键路径错误处理。",
                )
            )
        return ReviewReport(issues=issues)
