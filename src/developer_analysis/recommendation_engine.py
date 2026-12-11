from src.developer_analysis.expertise_matcher import (
    ExpertiseMatcher
)

from src.developer_analysis.recommendation_scorer import (
    RecommendationScorer
)

from src.developer_analysis.recommendation_explainer import (
    RecommendationExplainer
)

from src.developer_analysis.config import (
    MAX_RECOMMENDATIONS
)


class RecommendationEngine:

    def __init__(self):

        self.matcher = ExpertiseMatcher()
        self.scorer = RecommendationScorer()
        self.explainer = RecommendationExplainer()

    def recommend(
        self,
        issue_title,
        issue_body,
        profiles,
        top_n=MAX_RECOMMENDATIONS
    ):

        if not issue_title or not issue_title.strip():
            raise ValueError("Issue title is required.")

        if not 1 <= top_n <= MAX_RECOMMENDATIONS:
            raise ValueError(
                "Invalid number of recommendations."
            )

        if profiles.empty:
            return profiles.copy()

        eligible = profiles[
            profiles["historical_issues"] > 0
        ].copy()

        if eligible.empty:
            return eligible

        matched = self.matcher.match(
            issue_title,
            issue_body,
            eligible
        )

        matched = matched[
            matched["expertise_similarity"] > 0
        ].copy()

        if matched.empty:
            return matched

        scored = self.scorer.calculate_scores(matched)

        ranked = scored.sort_values(
            by=[
                "recommendation_score",
                "expertise_similarity",
                "username"
            ],
            ascending=[False, False, True]
        ).head(top_n).reset_index(drop=True)

        ranked.insert(
            0,
            "recommendation_rank",
            range(1, len(ranked) + 1)
        )

        explanations = [
            self.explainer.explain(developer)
            for _, developer in ranked.iterrows()
        ]

        for column in explanations[0]:
            ranked[column] = [
                explanation[column]
                for explanation in explanations
            ]

        return ranked