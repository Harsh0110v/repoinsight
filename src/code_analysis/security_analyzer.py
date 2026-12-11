import json
import subprocess
import sys


class SecurityAnalyzer:

    def analyze_file(self, file_path):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-f",
                "json",
                "-q",
                str(file_path)
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(
                f"Bandit analysis failed: {result.stderr}"
            )

        report = json.loads(result.stdout)

        if report.get("errors"):
            raise RuntimeError(
                f"Bandit scan errors: {report['errors']}"
            )

        findings = report.get("results", [])

        return {
            "security_findings": len(findings),
            "high_security_findings": sum(
                item["issue_severity"] == "HIGH"
                for item in findings
            ),
            "medium_security_findings": sum(
                item["issue_severity"] == "MEDIUM"
                for item in findings
            ),
            "low_security_findings": sum(
                item["issue_severity"] == "LOW"
                for item in findings
            ),
            "security_details": [
                {
                    "line": item["line_number"],
                    "severity": item["issue_severity"],
                    "confidence": item["issue_confidence"],
                    "description": item["issue_text"],
                    "test_id": item["test_id"]
                }
                for item in findings
            ]
        }