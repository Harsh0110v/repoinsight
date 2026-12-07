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

    def get_top_factor(self, issue):
        contributions = {
            name: issue[column]
            for column, name in self.factors.items()
            if pd.notna(issue[column])
            and issue[column] > 0
        }

        if not contributions:
            return "No significant factor"

        return max(
            contributions,
            key=contributions.get
        )

    def generate_explanation(self, issue):
        if pd.isna(issue["priority_score"]):
            return "Insufficient data to calculate priority."

        contributions = [
            (name, issue[column])
            for column, name in self.factors.items()
            if pd.notna(issue[column])
            and issue[column] > 0
        ]

        contributions.sort(
            key=lambda item: item[1],
            reverse=True
        )

        reasons = [
            f"{name}: {value:.2f} points"
            for name, value in contributions[:3]
        ]

        explanation = (
            f"Priority score: "
            f"{issue['priority_score']:.2f}/100. "
        )

        if reasons:
            explanation += (
                "Main contributing factors: "
                + "; ".join(reasons)
                + "."
            )
        else:
            explanation += (
                "No significant contributing factors."
            )

        if issue["requires_critical_review"] == 1:
            explanation += (
                " Potential critical severity detected. "
                "Manual review required."
            )

        return explanation

    def recommend_action(self, issue):
        if issue["state"] == "closed":
            return "Retain for historical analysis."

        if issue["requires_critical_review"] == 1:
            return (
                "Review immediately and verify "
                "potential critical impact."
            )

        if issue["priority_level"] == "Unknown":
            return "Review missing issue information."

        if issue["priority_level"] == "Critical":
            return (
                "Escalate for immediate maintainer review."
            )

        if issue["priority_level"] == "High":
            return (
                "Prioritize investigation and assign "
                "an appropriate developer."
            )

        if issue["priority_level"] == "Medium":
            return (
                "Schedule investigation in an "
                "upcoming development cycle."
            )

        return "Monitor and review during routine triage."

    def explain_dataset(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["top_priority_factor"] = (
            dataframe.apply(
                self.get_top_factor,
                axis=1
            )
        )

        dataframe["priority_explanation"] = (
            dataframe.apply(
                self.generate_explanation,
                axis=1
            )
        )

        dataframe["recommended_action"] = (
            dataframe.apply(
                self.recommend_action,
                axis=1
            )
        )

        return dataframe