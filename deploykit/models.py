"""Data models for deploykit scan results."""

import json
from enum import Enum
from typing import Any, Optional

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

    def to_sarif(self) -> dict[str, Any]:
        SARIF_SEVERITY = {
            Severity.PASS: "note",
            Severity.WARN: "warning",
            Severity.FAIL: "error",
        }
        results = []
        for check in self.checks:
            result: dict[str, Any] = {
                "ruleId": f"deploykit/{check.category}/{check.name}",
                "level": SARIF_SEVERITY[check.severity],
                "message": {"text": check.message},
            }
            if check.file:
                location: dict[str, Any] = {
                    "physicalLocation": {
                        "artifactLocation": {"uri": check.file},
                    }
                }
                if check.line:
                    location["physicalLocation"]["region"] = {"startLine": check.line}
                result["locations"] = [location]
            if check.suggestion:
                result["fixes"] = [{"description": {"text": check.suggestion}}]
            results.append(result)

        return {
            "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/main/sarif-2.1/schema/sarif-schema-2.1.0.json",
            "version": "2.1.0",
            "runs": [{
                "tool": {
                    "driver": {
                        "name": "deploykit",
                        "informationUri": "https://github.com/Mansi2221/deploykit",
                        "version": "0.1.0",
                    }
                },
                "results": results,
            }],
        }

    def to_sarif_json(self) -> str:
        return json.dumps(self.to_sarif(), indent=2)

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

    def diff(self, baseline: "Report") -> dict[str, Any]:
        severity_rank = {Severity.PASS: 0, Severity.WARN: 1, Severity.FAIL: 2}
        baseline_map = {c.name: c for c in baseline.checks}
        current_map = {c.name: c for c in self.checks}

        regressions = []
        improvements = []
        new_checks = []

        for name, check in current_map.items():
            prev = baseline_map.get(name)
            if prev is None:
                new_checks.append(check)
            elif severity_rank[check.severity] > severity_rank[prev.severity]:
                regressions.append({"check": name, "was": prev.severity.value, "now": check.severity.value})
            elif severity_rank[check.severity] < severity_rank[prev.severity]:
                improvements.append({"check": name, "was": prev.severity.value, "now": check.severity.value})

        removed = [name for name in baseline_map if name not in current_map]

        return {
            "score_delta": round(self.score - baseline.score, 1),
            "regressions": regressions,
            "improvements": improvements,
            "new_checks": [c.name for c in new_checks],
            "removed_checks": removed,
            "has_regressions": len(regressions) > 0,
        }
