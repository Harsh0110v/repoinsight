from src.github_client import GitHubClient


class ParticipationCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_issues(self, owner, repository):

        issues = self.client.get_paginated(
            f"/repos/{owner}/{repository}/issues",
            params={
                "state": "closed",
                "sort": "updated",
                "direction": "desc"
            },
            max_pages=5
        )

        return [
            issue for issue in issues
            if "pull_request" not in issue
        ]

    def collect_comments(self, owner, repository, number):

        return self.client.get_paginated(
            f"/repos/{owner}/{repository}/issues/{number}/comments",
            max_pages=1
        )

    def collect_participation(self, owner, repository):

        issues = self.collect_issues(owner, repository)

        records = []

        for issue in issues:

            participants = {}

            def register(user, role):

                user = user or {}

                username = user.get("login")

                if not username:
                    return

                if user.get("type") == "Bot":
                    return

                if username.lower().endswith("[bot]"):
                    return

                participant = participants.setdefault(
                    username.lower(),
                    {
                        "author": False,
                        "assignee": False,
                        "commenter": False
                    }
                )

                participant[role] = True

            register(issue.get("user"), "author")

            for assignee in issue.get("assignees", []):
                register(assignee, "assignee")

            if issue.get("comments", 0) > 0:

                comments = self.collect_comments(
                    owner,
                    repository,
                    issue["number"]
                )

                for comment in comments:
                    register(
                        comment.get("user"),
                        "commenter"
                    )

            labels = [
                label["name"]
                for label in issue.get("labels", [])
                if label.get("name")
            ]

            for username, roles in participants.items():

                records.append({
                    "username": username,
                    "issue_number": issue["number"],
                    "title": issue.get("title") or "",
                    "body": issue.get("body") or "",
                    "labels": labels,
                    "closed_at": issue.get("closed_at"),
                    "is_author": roles["author"],
                    "is_assignee": roles["assignee"],
                    "is_commenter": roles["commenter"]
                })

        return records