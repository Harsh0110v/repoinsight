from src.github_client import GitHubClient


class IssueCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_issues(
        self,
        owner,
        repository,
        state="all",
        max_pages=5
    ):
        endpoint = f"repos/{owner}/{repository}/issues"

        params = {
            "state": state,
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

        return issues

    def collect_labels(self, owner, repository, max_pages=3):
        endpoint = f"repos/{owner}/{repository}/labels"

        return self.client.get_paginated(
            endpoint,
            max_pages=max_pages
        )

    def collect_comments(
        self,
        owner,
        repository,
        issue_number,
        max_pages=2
    ):
        endpoint = (
            f"repos/{owner}/{repository}/issues/"
            f"{issue_number}/comments"
        )

        return self.client.get_paginated(
            endpoint,
            max_pages=max_pages
        )

    def collect_reactions(
        self,
        owner,
        repository,
        issue_number,
        max_pages=2
    ):
        endpoint = (
            f"repos/{owner}/{repository}/issues/"
            f"{issue_number}/reactions"
        )

        return self.client.get_paginated(
            endpoint,
            max_pages=max_pages
        )