import json
import subprocess
import sys


class QualityAnalyzer:
    def analyze_file(self, file_path):
        result = subprocess.run(
            [
                sys.executable, "-m", "ruff", "check",
                "--isolated", "--no-cache", "--select", "E,F,B",
                "--output-format", "json", str(file_path)
            ],
            capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=30
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(f"Ruff analysis failed: {result.stderr}")

        findings = json.loads(result.stdout)
        codes = [item.get("code") or "" for item in findings]

        return {
            "quality_findings": len(findings),
            "error_findings": sum(code.startswith("E") for code in codes),
            "pyflakes_findings": sum(code.startswith("F") for code in codes),
            "bugbear_findings": sum(code.startswith("B") for code in codes),
            "quality_details": [
                {
                    "code": item.get("code"),
                    "line": item["location"]["row"],
                    "message": item["message"]
                }
                for item in findings
            ]
        }