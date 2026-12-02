import pandas as pd

from src.issue_collector import IssueCollector
from src.issue_processor import IssueProcessor


class DatasetBuilder:

    def __init__(self):
        self.collector = IssueCollector()
        self.processor = IssueProcessor()

        self.columns = [
            "issue_id",
            "issue_number",
            "title",
            "body",
            "state",
            "author",
            "created_at",
            "updated_at",
            "closed_at",
            "comments_count",
            "reactions_count",
            "labels",
            "labels_count",
            "assignees_count",
            "author_association",
            "locked",
            "url"
        ]

    def build_dataset(
        self,
        owner,
        repository,
        state="all",
        max_pages=5
    ):
        issues = self.collector.collect_issues(
            owner,
            repository,
            state=state,
            max_pages=max_pages
        )

        processed_issues = self.processor.process_issues(issues)

        dataframe = pd.DataFrame(
            processed_issues,
            columns=self.columns
        )

        dataframe.insert(0, "repository", repository)
        dataframe.insert(0, "repository_owner", owner)

        return dataframe