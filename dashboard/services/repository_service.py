import pandas as pd

from src.url_parser import parse_repository_url
from src.github_client import GitHubClient
from src.dataset_builder import DatasetBuilder
from src.cleaning_pipeline import CleaningPipeline
from src.feature_pipeline import FeaturePipeline
from src.priority_pipeline import PriorityPipeline
from src.issue_ranker import IssueRanker
from src.duplicate_pipeline import DuplicatePipeline


class RepositoryService:

    def __init__(self):
        self.client = GitHubClient()
        self.dataset_builder = DatasetBuilder()
        self.cleaning_pipeline = CleaningPipeline()
        self.feature_pipeline = FeaturePipeline()
        self.priority_pipeline = PriorityPipeline()
        self.issue_ranker = IssueRanker()
        self.duplicate_pipeline = DuplicatePipeline()

    def analyze_repository(
        self,
        repository_url,
        max_pages=5,
        duplicate_threshold=0.5
    ):
        if max_pages < 1:
            raise ValueError(
                "At least one page must be collected."
            )

        owner, repository = parse_repository_url(
            repository_url
        )

        metadata = self.client.get_repository(
            owner,
            repository
        )

        raw_dataset = self.dataset_builder.build_dataset(
            owner,
            repository,
            state="all",
            max_pages=max_pages
        )

        if raw_dataset.empty:
            raise ValueError(
                "No issues were found in this repository sample."
            )

        cleaned_dataset = self.cleaning_pipeline.run(
            raw_dataset
        )

        if cleaned_dataset.empty:
            raise ValueError(
                "No valid issues remain after cleaning."
            )

        reference_time = pd.Timestamp.now(tz="UTC")

        featured_dataset = self.feature_pipeline.run(
            cleaned_dataset,
            reference_time=reference_time
        )

        scored_dataset = self.priority_pipeline.run(
            featured_dataset
        )

        ranked_issues = self.issue_ranker.rank_issues(
            scored_dataset,
            open_only=True
        )

        duplicate_candidates = self.duplicate_pipeline.run(
            featured_dataset,
            threshold=duplicate_threshold
        )

        return {
            "repository_url": repository_url,
            "repository_owner": owner,
            "repository_name": repository,
            "repository_metadata": metadata,
            "raw_dataset": raw_dataset,
            "cleaned_dataset": cleaned_dataset,
            "featured_dataset": featured_dataset,
            "scored_dataset": scored_dataset,
            "ranked_issues": ranked_issues,
            "duplicate_candidates": duplicate_candidates,
            "analysis_completed": True,
            "analysis_time": reference_time.isoformat()
        }