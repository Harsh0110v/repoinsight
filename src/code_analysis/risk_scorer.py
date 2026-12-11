from src.code_analysis.config import RISK_WEIGHTS


class RiskScorer:

    def calculate_score(self, metrics):
        complexity = min(
            metrics["maximum_complexity"] / 20,
            1.0
        )

        security = min(
            (
                metrics["high_security_findings"] * 5
                + metrics["medium_security_findings"] * 3
                + metrics["low_security_findings"]
            ) / 10,
            1.0
        )

        quality = min(
            metrics["quality_findings"] / 20,
            1.0
        )

        factors = {
            "complexity": complexity,
            "security": security,
            "quality": quality
        }

        contributions = {
            name: round(
                value * RISK_WEIGHTS[name] * 100,
                2
            )
            for name, value in factors.items()
        }

        score = round(sum(contributions.values()), 2)

        return {
            "risk_score": score,
            "complexity_contribution": contributions["complexity"],
            "security_contribution": contributions["security"],
            "quality_contribution": contributions["quality"],
            "requires_security_review": (
                metrics["high_security_findings"] > 0
            )
        }