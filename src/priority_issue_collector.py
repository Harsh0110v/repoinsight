import pandas as pd

from src.github_client import GitHubClient
from src.issue_processor import IssueProcessor
from src.ground_truth_config import (
    REPOSITORY_PRIORITY_LABELS,
    MAX_ISSUES_PER_LABEL,
    MAX_PAGES_PER_LABEL
)


class PriorityIssueCollector:

    def __init__(self):
        self.client = GitHubClient()
        self.processor = IssueProcessor()

    def collect_by_label(
        self,
        owner,
        repository,
        label,
        max_issues=MAX_ISSUES_PER_LABEL,
        max_pages=MAX_PAGES_PER_LABEL
    ):
        if max_issues < 1 or max_pages < 1:
            raise ValueError(
                "Collection limits must be positive."
            )

        endpoint = f"repos/{owner}/{repository}/issues"

        params = {
            "state": "all",
            "labels": label,
            "sort": "created",
            "direction": "desc"
        }

        records = self.client.get_paginated(
            endpoint,
            params=params,
            max_pages=max_pages
        )

        issues = [
            record for record in records
            if "pull_request" not in record
        ]

        return issues[:max_issues]

    def collect_repository(
        self,
        repository_name,
        max_issues=MAX_ISSUES_PER_LABEL
    ):
        if repository_name not in REPOSITORY_PRIORITY_LABELS:
            raise ValueError(
                "Unsupported research repository."
            )

        owner, repository = repository_name.split("/")

        mapping = REPOSITORY_PRIORITY_LABELS[
            repository_name
        ]

        records = []
        statistics = []

        for label, priority in mapping.items():

            issues = self.collect_by_label(
                owner,
                repository,
                label,
                max_issues=max_issues
            )

            processed = self.processor.process_issues(
                issues
            )

            for issue in processed:
                issue["repository_owner"] = owner
                issue["repository"] = repository

                records.append(issue)

            statistics.append({
                "repository": repository_name,
                "label": label,
                "priority": priority,
                "collected": len(processed)
            })

        dataframe = pd.DataFrame(records)

        if not dataframe.empty:
            dataframe = dataframe.drop_duplicates(
                subset=["issue_id"]
            ).reset_index(drop=True)

        return dataframe, statistics