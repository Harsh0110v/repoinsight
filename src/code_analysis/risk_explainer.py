class RiskExplainer:

    def explain(self, metrics):
        factors = {
            "Code complexity": metrics["complexity_contribution"],
            "Security findings": metrics["security_contribution"],
            "Code quality": metrics["quality_contribution"]
        }

        main_factor = max(factors, key=factors.get)

        if metrics["risk_score"] == 0:
            main_factor = "No significant risk indicators"

        recommendations = []

        if metrics["high_security_findings"] > 0:
            recommendations.append(
                "Review high-severity security findings immediately."
            )

        elif metrics["security_findings"] > 0:
            recommendations.append(
                "Investigate potential security weaknesses."
            )

        if metrics["maximum_complexity"] >= 10:
            recommendations.append(
                "Consider simplifying complex functions."
            )

        if metrics["maintainability_index"] < 20:
            recommendations.append(
                "Review code maintainability and structure."
            )

        if metrics["quality_findings"] > 0:
            recommendations.append(
                "Review reported code quality findings."
            )

        if not recommendations:
            recommendations.append(
                "Continue routine maintenance and code review."
            )

        return {
            "main_risk_factor": main_factor,
            "risk_explanation": (
                f"File risk score: {metrics['risk_score']}/100. "
                f"Main risk factor: {main_factor}."
            ),
            "recommendations": recommendations
        }