from src.github_client import GitHubClient
from src.developer_analysis.config import MAX_CONTRIBUTORS


class ContributorCollector:
    def __init__(self):
        self.client = GitHubClient()

    def collect_contributors(self, owner, repository):
        contributors = self.client.get_paginated(
            f"/repos/{owner}/{repository}/contributors", max_pages=1
        )

        return [
            contributor for contributor in contributors
            if contributor.get("login")
            and contributor.get("type") == "User"
            and not contributor["login"].lower().endswith("[bot]")
        ][:MAX_CONTRIBUTORS]