"""Data models for deploykit scan results."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel


class Severity(str, Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class CheckResult(BaseModel):
    name: str
    category: str
    severity: Severity
    message: str
    file: Optional[str] = None
    line: Optional[int] = None
    suggestion: Optional[str] = None


class Report(BaseModel):
    project_path: str
    total_checks: int
    passed: int
    warnings: int
    failures: int
    score: float  # 0-100
    checks: list[CheckResult]
    cost_estimate: Optional[dict] = None

    def filter_by_severity(self, *severities: Severity) -> list[CheckResult]:
        return [c for c in self.checks if c.severity in severities]

    def filter_by_category(self, category: str) -> list[CheckResult]:
        return [c for c in self.checks if c.category == category]

    def summary(self) -> dict:
        categories: dict[str, dict[str, int]] = {}
        for check in self.checks:
            cat = categories.setdefault(check.category, {"pass": 0, "warn": 0, "fail": 0})
            cat[check.severity.value] += 1
        return {
            "score": self.score,
            "total": self.total_checks,
            "pass_rate": round(self.passed / self.total_checks * 100, 1) if self.total_checks else 0.0,
            "by_category": categories,
        }
