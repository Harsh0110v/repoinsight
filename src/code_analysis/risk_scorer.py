from src.code_analysis.config import RISK_WEIGHTS


class RiskScorer:
    def calculate_score(self, metrics):
        security_points = (
            metrics["high_security_findings"] * 5
            + metrics["medium_security_findings"] * 3
            + metrics["low_security_findings"]
        )

        factors = {
            "complexity": min(metrics["maximum_complexity"] / 20, 1.0),
            "security": min(security_points / 10, 1.0),
            "quality": min(metrics["quality_findings"] / 20, 1.0)
        }

        contributions = {
            name: round(value * RISK_WEIGHTS[name] * 100, 2)
            for name, value in factors.items()
        }

        return {
            "risk_score": round(sum(contributions.values()), 2),
            "complexity_contribution": contributions["complexity"],
            "security_contribution": contributions["security"],
            "quality_contribution": contributions["quality"],
            "requires_security_review": metrics["high_security_findings"] > 0
        }