import pandas as pd


class PriorityExplainer:
    def __init__(self):
        self.factors = {
            "severity_contribution": "Issue severity",
            "engagement_contribution": "Community engagement",
            "age_contribution": "Issue age",
            "inactivity_contribution": "Issue inactivity",
            "repository_contribution": "Repository context"
        }

    def get_contributions(self, issue):
        return {
            name: issue[column]
            for column, name in self.factors.items()
            if pd.notna(issue[column]) and issue[column] > 0
        }

    def get_top_factor(self, issue):
        contributions = self.get_contributions(issue)

        if not contributions:
            return "No significant factor"

        return max(contributions, key=contributions.get)

    def generate_explanation(self, issue):
        if pd.isna(issue["priority_score"]):
            return "Insufficient data to calculate priority."

        contributions = sorted(
            self.get_contributions(issue).items(),
            key=lambda item: item[1], reverse=True
        )
        reasons = [
            f"{name}: {value:.2f} points"
            for name, value in contributions[:3]
        ]

        explanation = f"Priority score: {issue['priority_score']:.2f}/100. "

        if reasons:
            explanation += "Main contributing factors: " + "; ".join(reasons) + "."
        else:
            explanation += "No significant contributing factors."

        if issue["requires_critical_review"] == 1:
            explanation += (
                " Potential critical severity detected. Manual review required."
            )

        return explanation

    def recommend_action(self, issue):
        if issue["state"] == "closed":
            return "Retain for historical analysis."

        if issue["requires_critical_review"] == 1:
            return "Review immediately and verify potential critical impact."

        actions = {
            "Unknown": "Review missing issue information.",
            "Critical": "Escalate for immediate maintainer review.",
            "High": "Prioritize investigation and assign an appropriate developer.",
            "Medium": "Schedule investigation in an upcoming development cycle."
        }
        return actions.get(
            issue["priority_level"], "Monitor and review during routine triage."
        )

    def explain_dataset(self, dataframe):
        dataframe = dataframe.copy()
        dataframe["top_priority_factor"] = dataframe.apply(self.get_top_factor, axis=1)
        dataframe["priority_explanation"] = dataframe.apply(self.generate_explanation, axis=1)
        dataframe["recommended_action"] = dataframe.apply(self.recommend_action, axis=1)
        return dataframe