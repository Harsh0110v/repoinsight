from src.github_client import GitHubClient

from src.developer_analysis.config import (
    MAX_CONTRIBUTORS
)


class ContributorCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_contributors(self, owner, repository):

        endpoint = (
            f"/repos/{owner}/{repository}/contributors"
        )

        contributors = self.client.get_paginated(
            endpoint,
            max_pages=1
        )

        contributors = [
            contributor
            for contributor in contributors
            if contributor.get("login")
            and contributor.get("type") == "User"
            and not contributor["login"].lower().endswith(
                "[bot]"
            )
        ]

        return contributors[:MAX_CONTRIBUTORS]