class RecommendationExplainer:

    def explain(self, developer):

        factors = {
            "Relevant issue history":
                developer["expertise_contribution"],

            "Historical participation":
                developer["experience_contribution"],

            "Recent issue participation":
                developer["activity_contribution"],

            "Repository contributions":
                developer["contributions_contribution"]
        }

        main_factor = max(factors, key=factors.get)

        similarity = (
            developer["expertise_similarity"] * 100
        )

        reasons = [
            (
                f"Participated in "
                f"{developer['historical_issues']} "
                "sampled historical issues."
            ),
            (
                f"Historical issue text similarity: "
                f"{similarity:.2f}%."
            ),
            (
                f"Associated with "
                f"{developer['recent_issues']} issues "
                "closed within the last 90 days."
            ),
            (
                f"GitHub reports "
                f"{developer['contributions']} "
                "repository contributions."
            )
        ]

        if similarity == 0:
            reasons.append(
                "No textual expertise match was found."
            )

        if developer["historical_issues"] < 3:
            reasons.append(
                "Limited historical evidence is available."
            )

        return {
            "main_recommendation_factor": main_factor,
            "recommendation_reasons": reasons,
            "recommendation_explanation": (
                f"{developer['username']} received a "
                f"suitability score of "
                f"{developer['recommendation_score']}/100. "
                f"Main factor: {main_factor}."
            )
        }