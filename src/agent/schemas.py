from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


IssueType = Literal["bug", "security", "performance", "maintainability", "style"]
Severity = Literal["low", "medium", "high", "critical"]


class ReviewIssue(BaseModel):
    issue_type: IssueType
    severity: Severity
    location: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    suggestion: str = Field(min_length=1)


class ReviewReport(BaseModel):
    issues: list[ReviewIssue] = Field(default_factory=list)


class RefactorResult(BaseModel):
    patch: str
    notes: list[str] = Field(default_factory=list)
