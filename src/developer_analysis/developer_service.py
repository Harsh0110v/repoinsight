from src.url_parser import parse_repository_url

from src.developer_analysis.contributor_collector import (
    ContributorCollector
)
from src.developer_analysis.contributor_processor import (
    ContributorProcessor
)
from src.developer_analysis.participation_collector import (
    ParticipationCollector
)
from src.developer_analysis.participation_processor import (
    ParticipationProcessor
)
from src.developer_analysis.profile_builder import (
    ProfileBuilder
)
from src.developer_analysis.recommendation_engine import (
    RecommendationEngine
)


class DeveloperService:

    def __init__(self):
        self.contributor_collector = ContributorCollector()
        self.contributor_processor = ContributorProcessor()

        self.participation_collector = ParticipationCollector()
        self.participation_processor = ParticipationProcessor()

        self.profile_builder = ProfileBuilder()
        self.engine = RecommendationEngine()

    def build_repository_profiles(self, repository_url):

        owner, repository = parse_repository_url(
            repository_url
        )

        contributors = self.contributor_collector.collect_contributors(
            owner,
            repository
        )

        contributor_dataset = (
            self.contributor_processor.process_contributors(
                contributors
            )
        )

        if contributor_dataset.empty:
            raise ValueError(
                "No eligible contributors found."
            )

        records = (
            self.participation_collector.collect_participation(
                owner,
                repository
            )
        )

        participation = (
            self.participation_processor.process(records)
        )

        profiles = self.profile_builder.build_profiles(
            contributor_dataset,
            participation
        )

        experienced = int(
            (profiles["historical_issues"] > 0).sum()
        )

        return {
            "repository": f"{owner}/{repository}",
            "repository_url": repository_url,
            "contributors": len(contributor_dataset),
            "participation_records": len(participation),
            "experienced_contributors": experienced,
            "history_coverage": round(
                experienced / len(profiles) * 100,
                2
            ),
            "profiles": profiles
        }

    def recommend_developers(
        self,
        issue_title,
        issue_body,
        profiles,
        top_n=5
    ):

        return self.engine.recommend(
            issue_title,
            issue_body,
            profiles,
            top_n
        )